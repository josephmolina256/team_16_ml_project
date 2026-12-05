import base64
import csv
import json
import re
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "spotify_genre_classification_deprecated.ipynb"
OUTLINE_PATH = ROOT / "FINAL_PRESENTATION.md"
SPEAKER_NOTES_PATH = ROOT / "PRESENTATION_SPEAKER_NOTES.md"
OUTPUT_PATH = ROOT / "FINAL_PRESENTATION.pptx"
CV_RESULTS_PATH = ROOT / "results" / "genre_topk_sweep" / "cv.csv"
TEST_RESULTS_PATH = ROOT / "results" / "genre_topk_sweep" / "test.csv"
ARTIST_RESULTS_PATH = ROOT / "results" / "genre_topk_sweep" / "artist_cv.csv"

WIDTH = 13.333
HEIGHT = 7.5
FONT = "Aptos"
NAVY = RGBColor(25, 45, 70)
TEAL = RGBColor(31, 137, 132)
INK = RGBColor(42, 52, 65)
MUTED = RGBColor(102, 113, 127)
PAPER = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)


@dataclass
class Slide:
    key: str
    number: str
    title: str
    duration: str
    speaker: str
    bullets: list
    source: str
    figure_cell: str
    intro: str
    table_headers: list
    table_rows: list


def plain_text(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.replace("**", "").replace("__", "").replace("`", "").strip()


def parse_markdown_table(lines):
    rows = []
    for line in lines:
        if not line.strip().startswith("|"):
            continue
        values = [value.strip() for value in line.strip().strip("|").split("|")]
        if values and all(re.fullmatch(r"[-: ]+", value) for value in values):
            continue
        rows.append([plain_text(value) for value in values])
    return (rows[0], rows[1:]) if rows else ([], [])


def parse_slide_outline(markdown):
    all_headings = list(re.finditer(r"(?m)^## .+$", markdown))
    headings = [
        (index, match)
        for index, match in enumerate(all_headings)
        if re.match(r"## (Slide \d+: .+|Backup Slide [A-Z]: .+)$", match.group())
    ]
    slides = []

    for heading_index, match in headings:
        heading = match.group()[3:].strip()
        end = (
            all_headings[heading_index + 1].start()
            if heading_index + 1 < len(all_headings) else len(markdown)
        )
        lines = markdown[match.end():end].splitlines()
        is_backup = heading.startswith("Backup Slide ")
        duration_match = re.search(r"\(([^()]*)\)\s*$", heading)
        duration = duration_match.group(1) if duration_match else ""
        heading_without_duration = (
            heading[:duration_match.start()].strip() if duration_match else heading
        )

        if is_backup:
            key = heading_without_duration.split(":", 1)[0].strip()
            number = key.split()[-1]
            title = heading_without_duration.split(":", 1)[1].strip()
        else:
            prefix, title = heading_without_duration.split(":", 1)
            number = prefix.split()[1]
            key = f"Slide {number}"

        speaker = ""
        source = ""
        figure_cell = ""
        bullets = []
        paragraphs = []
        table_lines = []

        for line in lines:
            stripped = line.strip()
            if stripped.startswith("|"):
                table_lines.append(stripped)
                continue
            metadata = re.match(
                r"^\*\*(Speaker|Sources?|Graphic|Visual|Statistics|Figure cell):\*\*\s*(.*)$",
                stripped,
            )
            if metadata:
                label, value = metadata.groups()
                value = value.rstrip("\\").strip()
                if label == "Speaker":
                    speaker = plain_text(value)
                elif label in ("Source", "Sources"):
                    candidate = plain_text(value)
                    if candidate.casefold() not in ("none", "none required"):
                        source = candidate
                elif label == "Figure cell":
                    figure_cell = value.strip("`")
                continue
            if stripped.startswith("- "):
                bullets.append(plain_text(stripped[2:]))
            elif stripped:
                paragraphs.append(plain_text(stripped.rstrip("\\")))

        table_headers, table_rows = parse_markdown_table(table_lines)
        slides.append(Slide(
            key=key,
            number=number,
            title=plain_text(title),
            duration=plain_text(duration),
            speaker=speaker,
            bullets=bullets,
            source=source,
            figure_cell=figure_cell,
            intro=" ".join(paragraphs),
            table_headers=table_headers,
            table_rows=table_rows,
        ))

    if not slides:
        raise ValueError(f"No slide sections found in {OUTLINE_PATH}.")
    timed_slides = [slide for slide in slides if slide.key.startswith("Slide ")]
    expected_numbers = [str(number) for number in range(1, len(timed_slides) + 1)]
    if [slide.number for slide in timed_slides] != expected_numbers:
        raise ValueError("Slide numbers in FINAL_PRESENTATION.md must be sequential from 1.")
    if any(not slide.speaker or not slide.duration for slide in slides):
        raise ValueError("Every slide needs **Speaker:** metadata and a duration in its heading.")
    if any(not slide.bullets and not slide.table_rows for slide in slides):
        raise ValueError("Every slide needs visible Markdown bullets or a Markdown table.")
    return slides


def parse_speaker_notes(markdown):
    all_headings = list(re.finditer(r"(?m)^## .+$", markdown))
    notes_by_key = {}
    for index, match in enumerate(all_headings):
        heading = match.group()[3:]
        if not re.match(r"(?:Slide \d+:|Backup Slide [A-Z]:)", heading):
            continue
        key_match = re.match(r"(Slide \d+|Backup Slide [A-Z]):", heading)
        if not key_match:
            continue
        key = key_match.group(1)
        end = all_headings[index + 1].start() if index + 1 < len(all_headings) else len(markdown)
        notes_by_key[key] = markdown[match.start():end].strip()
    return notes_by_key


def load_notebook_figures():
    if not NOTEBOOK_PATH.exists():
        raise FileNotFoundError(f"Executed notebook not found: {NOTEBOOK_PATH}")
    notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
    return {cell.get("id"): cell for cell in notebook["cells"]}


def figure_bytes(cells, cell_id):
    cell_id, separator, image_number = cell_id.partition("#")
    image_index = int(image_number) - 1 if separator else 0
    cell = cells.get(cell_id)
    if cell is None:
        raise ValueError(f"Notebook cell {cell_id!r} was not found.")
    images = []
    for output in cell.get("outputs", []):
        image = output.get("data", {}).get("image/png")
        if image:
            if isinstance(image, list):
                image = "".join(image)
            images.append(base64.b64decode(image))
    if 0 <= image_index < len(images):
        return images[image_index]
    if images:
        raise ValueError(
            f"Notebook cell {cell_id!r} has {len(images)} figures; "
            f"figure index {image_index + 1} was requested."
        )
    raise ValueError(f"Notebook cell {cell_id!r} has no saved PNG figure.")


def topk_popularity_values(cells, cell_id):
    cell_id = cell_id.partition("#")[0]
    cell = cells.get(cell_id)
    if cell is None:
        raise ValueError(f"Notebook cell {cell_id!r} was not found.")

    for output in cell.get("outputs", []):
        text = output.get("data", {}).get("text/plain")
        if isinstance(text, list):
            text = "".join(text)
        if not text or "mean" not in text or "count" not in text:
            continue
        rankings = []
        for line in text.splitlines():
            match = re.fullmatch(r"\s*([^\s]+)\s+(-?\d+(?:\.\d+)?)\s+\d+\s*", line)
            if match:
                rankings.append((match.group(1), float(match.group(2))))
        if rankings:
            return sorted(rankings, key=lambda ranking: ranking[1], reverse=True)

    raise ValueError(
        f"Notebook cell {cell_id!r} has no saved genre mean/count table."
    )


def add_text(slide, x, y, w, h, text, size=18, color=INK, bold=False,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    frame.margin_left = Inches(0.04)
    frame.margin_right = Inches(0.04)
    frame.margin_top = Inches(0.02)
    frame.margin_bottom = Inches(0.02)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.text = text
    paragraph.font.name = FONT
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color
    return shape


def add_bullets(slide, x, y, w, h, items, size=17):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    frame.margin_left = Inches(0.04)
    frame.margin_right = Inches(0.04)
    frame.margin_top = Inches(0.03)
    frame.margin_bottom = Inches(0.03)
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = f"•  {item}"
        paragraph.font.name = FONT
        paragraph.font.size = Pt(size)
        paragraph.font.color.rgb = INK
        paragraph.space_after = Pt(10)
        paragraph.level = 0
    return shape


def add_picture_fit(slide, image_data, x, y, max_w, max_h):
    image = Image.open(BytesIO(image_data))
    image_w, image_h = image.size
    scale = min(max_w / image_w, max_h / image_h)
    width = image_w * scale
    height = image_h * scale
    left = x + (max_w - width) / 2
    top = y + (max_h - height) / 2
    return slide.shapes.add_picture(
        BytesIO(image_data), Inches(left), Inches(top),
        width=Inches(width), height=Inches(height),
    )


def add_table(slide, x, y, w, h, headers, rows):
    table_shape = slide.shapes.add_table(
        len(rows) + 1, len(headers),
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    table = table_shape.table
    if len(headers) == 5:
        if "Best CV model and features" in headers:
            proportions = [0.09, 0.16, 0.37, 0.19, 0.19]
        elif headers[0] == "Model":
            proportions = [0.30, 0.175, 0.175, 0.175, 0.175]
        else:
            proportions = [0.10, 0.18, 0.20, 0.27, 0.24]
        for index, proportion in enumerate(proportions):
            table.columns[index].width = Inches(w * proportion)
    elif len(headers) == 4:
        proportions = [0.22, 0.27, 0.18, 0.33]
        for index, proportion in enumerate(proportions):
            table.columns[index].width = Inches(w * proportion)
    for row_index, values in enumerate([headers] + rows):
        for col_index, value in enumerate(values):
            cell = table.cell(row_index, col_index)
            cell.text = str(value)
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if row_index == 0 else (
                WHITE if row_index % 2 else PAPER
            )
            cell.text_frame.word_wrap = True
            cell.text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.name = FONT
                paragraph.font.size = Pt(10 if row_index else 10.5)
                paragraph.font.bold = row_index == 0
                paragraph.font.color.rgb = WHITE if row_index == 0 else INK
    return table_shape


MODEL_CV_TASKS = {
    "Backup Slide B": ("Dummy majority", "structured"),
    "Backup Slide C": ("KNN", "structured"),
    "Backup Slide D": ("Decision Tree", "structured"),
    "Backup Slide E": ("Logistic Regression", "structured"),
    "Backup Slide F": ("Random Forest", "structured"),
    "Backup Slide G": ("Extra Trees", "structured"),
    "Backup Slide H": ("HistGradientBoosting", "structured"),
    "Backup Slide I": ("RBF SVC", "structured"),
    "Backup Slide J": ("LinearSVC", "combined_char"),
    "Backup Slide K": ("MLP", "structured"),
}


def load_model_cv_series():
    scores = {}
    with CV_RESULTS_PATH.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            key = (row["model"], row["feature_set"])
            scores.setdefault(key, {})[int(row["k"])] = float(row["f1_macro_mean"])

    series = {}
    for slide_key, model_task in MODEL_CV_TASKS.items():
        task_scores = scores.get(model_task, {})
        missing = [k for k in (5, 10, 25, 50) if k not in task_scores]
        if missing:
            raise ValueError(f"{CV_RESULTS_PATH} is missing {model_task} scores for K={missing}.")
        series[slide_key] = [task_scores[k] for k in (5, 10, 25, 50)]
    return series


def load_artist_gap_metrics():
    test_accuracy = None
    with TEST_RESULTS_PATH.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["k"] == "5" and row["task"] == "LinearSVC | combined_char":
                test_accuracy = float(row["accuracy"])
                break
    if test_accuracy is None:
        raise ValueError(f"{TEST_RESULTS_PATH} is missing the K=5 primary finalist.")

    artist_scores = []
    with ARTIST_RESULTS_PATH.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["k"] == "5":
                artist_scores.append(float(row["accuracy"]))
    if not artist_scores:
        raise ValueError(f"{ARTIST_RESULTS_PATH} is missing the K=5 artist diagnostic.")
    return test_accuracy, min(artist_scores), max(artist_scores)


def add_panel(slide, x, y, w, h):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = RGBColor(225, 232, 238)
    return shape


def add_score_panel(slide, x, y, w, h, values, title, subtitle="", color=TEAL):
    add_panel(slide, x, y, w, h)
    add_text(slide, x + 0.24, y + 0.20, w - 0.48, 0.36, title, size=17, color=NAVY, bold=True)
    if subtitle:
        add_text(slide, x + 0.24, y + 0.58, w - 0.48, 0.34, subtitle, size=10, color=MUTED)

    labels = ("K=5", "K=10", "K=25", "K=50")
    row_top = y + 1.20
    row_gap = (h - 1.55) / len(values)
    label_w = 0.62
    value_w = 0.62
    bar_x = x + 0.24 + label_w
    bar_w = w - 0.48 - label_w - value_w
    for index, (label, value) in enumerate(zip(labels, values)):
        row_y = row_top + index * row_gap
        add_text(slide, x + 0.24, row_y, label_w - 0.08, 0.28, label, size=11, color=INK, bold=True)
        back = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bar_x), Inches(row_y + 0.03),
            Inches(bar_w), Inches(0.20),
        )
        back.fill.solid()
        back.fill.fore_color.rgb = RGBColor(232, 238, 242)
        back.line.fill.background()
        fill_width = max(0.025, bar_w * min(max(value, 0), 1))
        bar = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bar_x), Inches(row_y + 0.03),
            Inches(fill_width), Inches(0.20),
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = color
        bar.line.fill.background()
        add_text(
            slide, x + w - value_w - 0.20, row_y - 0.01, value_w, 0.28,
            f"{value:.3f}", size=11, color=NAVY, bold=True, align=PP_ALIGN.RIGHT,
        )


def add_feature_panel(slide):
    x, y, w, h = 7.05, 1.38, 5.70, 5.05
    add_panel(slide, x, y, w, h)
    add_text(slide, x + 0.24, y + 0.20, w - 0.48, 0.36, "FEATURE SETS", size=17, color=NAVY, bold=True)
    rows = [
        ("AUDIO", "10 Spotify audio features"),
        ("STRUCTURED", "Audio + explicit, key, mode, time signature"),
        ("TEXT", "Track / artist / album · word and character TF-IDF"),
        ("PRIMARY", "Combined structured + character text"),
        ("DIAGNOSTIC", "Popularity-assisted; kept separate"),
    ]
    for index, (label, detail) in enumerate(rows):
        row_y = y + 0.80 + index * 0.80
        accent = RGBColor(208, 142, 70) if label == "DIAGNOSTIC" else TEAL
        marker = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x + 0.24), Inches(row_y + 0.04),
            Inches(0.12), Inches(0.52),
        )
        marker.fill.solid()
        marker.fill.fore_color.rgb = accent
        marker.line.fill.background()
        add_text(slide, x + 0.50, row_y, w - 0.76, 0.25, label, size=10, color=accent, bold=True)
        add_text(slide, x + 0.50, row_y + 0.25, w - 0.78, 0.40, detail, size=12, color=INK)


def add_topk_panel(slide, rankings):
    x, y, w, h = 7.05, 1.38, 5.70, 5.05
    add_panel(slide, x, y, w, h)
    add_text(slide, x + 0.24, y + 0.20, w - 0.48, 0.36, "DISCOVERY-FOLD MEAN POPULARITY", size=16, color=NAVY, bold=True)
    add_text(slide, x + 0.24, y + 0.62, w - 0.48, 0.34, "K=5 selected labels · popularity is not a model input", size=10, color=MUTED)
    label_x = x + 0.24
    bar_x = x + 1.52
    bar_w = w - 2.44
    for index, (label, score) in enumerate(rankings):
        row_y = y + 1.17 + index * 0.61
        add_text(slide, label_x, row_y, 1.18, 0.28, label, size=11, color=INK, bold=True)
        background = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bar_x), Inches(row_y + 0.03),
            Inches(bar_w), Inches(0.22),
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RGBColor(232, 238, 242)
        background.line.fill.background()
        foreground = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bar_x), Inches(row_y + 0.03),
            Inches(bar_w * score / 60), Inches(0.22),
        )
        foreground.fill.solid()
        foreground.fill.fore_color.rgb = TEAL
        foreground.line.fill.background()
        add_text(slide, x + w - 0.82, row_y, 0.58, 0.28, f"{score:.1f}", size=10, color=NAVY, bold=True, align=PP_ALIGN.RIGHT)
    add_text(slide, x + 0.24, y + 4.45, w - 0.48, 0.34, "Complete comparisons: K=5  |  10  |  25  |  50", size=11, color=MUTED)


def add_evaluation_panel(slide):
    x, y, w, h = 7.05, 1.38, 5.70, 5.05
    add_panel(slide, x, y, w, h)
    add_text(slide, x + 0.24, y + 0.20, w - 0.48, 0.36, "EVALUATION FLOW", size=17, color=NAVY, bold=True)
    steps = [
        ("01", "DISCOVERY FOLD", "Rank genres by mean popularity"),
        ("02", "CLEAN + SPLIT", "Remove conflicting IDs; stratify each K"),
        ("03", "MODEL COMPARISON", "5-fold track-grouped CV + test summary"),
    ]
    for index, (number, title, detail) in enumerate(steps):
        row_y = y + 0.88 + index * 1.28
        circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(x + 0.25), Inches(row_y + 0.08),
            Inches(0.48), Inches(0.48),
        )
        circle.fill.solid()
        circle.fill.fore_color.rgb = TEAL
        circle.line.fill.background()
        add_text(slide, x + 0.25, row_y + 0.17, 0.48, 0.22, number, size=10, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, x + 0.90, row_y, w - 1.16, 0.28, title, size=11, color=TEAL, bold=True)
        add_text(slide, x + 0.90, row_y + 0.33, w - 1.18, 0.54, detail, size=13, color=INK)


def add_model_family_panel(slide):
    x, y, w, h = 7.05, 1.38, 5.70, 5.05
    add_panel(slide, x, y, w, h)
    add_text(slide, x + 0.24, y + 0.20, w - 0.48, 0.36, "MODEL FAMILIES", size=17, color=NAVY, bold=True)
    groups = [
        ("BASELINE", "Dummy majority"),
        ("REQUIRED", "KNN · Decision Tree · Logistic Regression · Random Forest"),
        ("EXTENSIONS", "Extra Trees · RBF SVC · LinearSVC · MLP · HistGradientBoosting"),
    ]
    for index, (label, detail) in enumerate(groups):
        row_y = y + 0.95 + index * 1.25
        add_text(slide, x + 0.27, row_y, w - 0.54, 0.28, label, size=10, color=TEAL, bold=True)
        add_text(slide, x + 0.27, row_y + 0.34, w - 0.58, 0.75, detail, size=14, color=INK)


def add_artist_gap_panel(slide, test_accuracy, artist_min, artist_max):
    x, y, w, h = 7.05, 1.38, 5.70, 5.05
    add_panel(slide, x, y, w, h)
    add_text(slide, x + 0.24, y + 0.20, w - 0.48, 0.36, "K=5 GENERALIZATION CHECK", size=16, color=NAVY, bold=True)
    add_text(slide, x + 0.24, y + 0.74, w - 0.48, 0.42, "Track-disjoint test accuracy", size=11, color=MUTED)
    chart_x, chart_w = x + 0.35, w - 0.70
    row_y = y + 1.35
    background = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(chart_x), Inches(row_y),
        Inches(chart_w), Inches(0.32),
    )
    background.fill.solid()
    background.fill.fore_color.rgb = RGBColor(232, 238, 242)
    background.line.fill.background()
    bar = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(chart_x), Inches(row_y),
        Inches(chart_w * test_accuracy), Inches(0.32),
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()
    add_text(slide, chart_x + chart_w * test_accuracy - 0.78, row_y + 0.02, 0.68, 0.24, f"{test_accuracy:.1%}", size=10, color=WHITE, bold=True, align=PP_ALIGN.RIGHT)

    add_text(slide, x + 0.24, y + 2.06, w - 0.48, 0.42, "Artist-disjoint fold accuracy range", size=11, color=MUTED)
    row_y = y + 2.74
    background = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(chart_x), Inches(row_y),
        Inches(chart_w), Inches(0.32),
    )
    background.fill.solid()
    background.fill.fore_color.rgb = RGBColor(232, 238, 242)
    background.line.fill.background()
    range_bar = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(chart_x + chart_w * artist_min), Inches(row_y),
        Inches(chart_w * (artist_max - artist_min)), Inches(0.32),
    )
    range_bar.fill.solid()
    range_bar.fill.fore_color.rgb = RGBColor(208, 142, 70)
    range_bar.line.fill.background()
    add_text(slide, chart_x + chart_w * artist_min - 0.35, row_y + 0.43, 0.75, 0.25, f"{artist_min:.1%}", size=10, color=INK)
    add_text(slide, chart_x + chart_w * artist_max - 0.35, row_y + 0.43, 0.75, 0.25, f"{artist_max:.1%}", size=10, color=INK, align=PP_ALIGN.RIGHT)
    add_text(slide, x + 0.24, y + 3.65, w - 0.48, 0.82, "Different split design; folds are uneven. Do not treat this as a directly comparable headline score.", size=12, color=INK)


def add_footer(slide, item):
    if item.source:
        add_text(slide, 0.62, 6.76, 12.0, 0.2, f"Source: {item.source}", size=7, color=MUTED)
    add_text(
        slide, 0.62, 7.05, 12.0, 0.2,
        f"Slide {item.number}  |  {item.speaker}  |  {item.duration}",
        size=9, color=MUTED,
    )


def add_cover(prs, item):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.48), Inches(0.16), Inches(3.55),
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()
    bullets = item.bullets
    add_text(slide, 1.25, 1.75, 10.9, 1.4, bullets[0], size=37, color=WHITE, bold=True)
    if len(bullets) > 1:
        add_text(slide, 1.28, 4.95, 10.7, 0.8, bullets[1], size=14, color=WHITE)
    if len(bullets) > 2:
        add_text(slide, 1.3, 6.05, 10.5, 0.45, bullets[2], size=14, color=RGBColor(211, 226, 236))
    add_footer(slide, item)
    return slide


def add_content_slide(prs, item, cells, model_cv_series, artist_gap_metrics):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER
    band = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(WIDTH), Inches(0.12),
    )
    band.fill.solid()
    band.fill.fore_color.rgb = TEAL
    band.line.fill.background()
    add_text(slide, 0.58, 0.33, 12.1, 0.65, item.title, size=27, color=NAVY, bold=True)

    if item.key == "Slide 3":
        add_bullets(slide, 0.65, 1.35, 6.05, 5.2, item.bullets, size=14)
        if not item.figure_cell:
            raise ValueError("Slide 3 needs a **Figure cell:** reference.")
        add_topk_panel(slide, topk_popularity_values(cells, item.figure_cell))
    elif item.key == "Slide 5":
        add_bullets(slide, 0.65, 1.35, 6.05, 5.2, item.bullets, size=14)
        add_feature_panel(slide)
    elif item.key == "Slide 6":
        add_bullets(slide, 0.65, 1.35, 6.05, 5.2, item.bullets, size=14)
        add_evaluation_panel(slide)
    elif item.key == "Slide 7":
        add_bullets(slide, 0.65, 1.35, 6.05, 5.2, item.bullets, size=15)
        add_model_family_panel(slide)
    elif item.key == "Slide 8":
        add_table(slide, 0.45, 1.45, 6.65, 3.75, item.table_headers, item.table_rows)
        add_score_panel(
            slide, 7.30, 1.45, 5.45, 3.75,
            model_cv_series["Backup Slide J"],
            "CV macro-F1 by class count",
            "LinearSVC · structured + character text",
        )
        if item.bullets:
            add_bullets(slide, 0.65, 5.35, 12.0, 1.15, item.bullets, size=12)
    elif item.key == "Slide 9" and item.table_rows and item.figure_cell:
        add_table(slide, 0.45, 1.4, 7.65, 3.7, item.table_headers, item.table_rows)
        add_picture_fit(slide, figure_bytes(cells, item.figure_cell), 8.35, 1.4, 4.35, 3.7)
        if item.bullets:
            add_bullets(slide, 0.65, 5.25, 12.0, 1.3, item.bullets, size=12)
    elif item.key == "Slide 11":
        add_bullets(slide, 0.65, 1.35, 6.05, 5.2, item.bullets, size=14)
        add_artist_gap_panel(slide, *artist_gap_metrics)
    elif item.key in MODEL_CV_TASKS:
        add_bullets(slide, 0.65, 1.35, 6.05, 5.2, item.bullets, size=14)
        subtitle = "Combined + character TF-IDF" if item.key == "Backup Slide J" else "Structured features"
        color = TEAL if item.key == "Backup Slide J" else NAVY
        add_score_panel(
            slide, 7.05, 1.38, 5.70, 5.05,
            model_cv_series[item.key], "Grouped CV macro-F1", subtitle, color,
        )
    elif item.table_rows and item.figure_cell:
        add_table(slide, 0.5, 1.4, 7.65, 3.7, item.table_headers, item.table_rows)
        add_picture_fit(slide, figure_bytes(cells, item.figure_cell), 8.35, 1.4, 4.35, 3.7)
        if item.bullets:
            add_bullets(slide, 0.65, 5.25, 12.0, 1.3, item.bullets, size=12)
    elif item.table_rows:
        if item.intro:
            add_text(slide, 0.72, 1.15, 11.9, 0.58, item.intro, size=13, color=INK)
        add_table(slide, 0.45, 1.85, 12.4, 4.65, item.table_headers, item.table_rows)
    elif item.figure_cell:
        bullets_size = 16 if len(item.bullets) <= 4 else 13
        add_bullets(slide, 0.65, 1.35, 6.15, 5.2, item.bullets, size=bullets_size)
        add_picture_fit(slide, figure_bytes(cells, item.figure_cell), 6.95, 1.4, 5.75, 5.0)
    else:
        if item.bullets:
            bullets_size = 18 if len(item.bullets) <= 3 else (
                15 if len(item.bullets) <= 5 else 13
            )
            add_bullets(slide, 0.75, 1.35, 11.85, 5.25, item.bullets, size=bullets_size)
        elif item.intro:
            add_text(slide, 0.75, 1.45, 11.85, 4.9, item.intro, size=19, color=INK)
    add_footer(slide, item)
    return slide


def build_deck():
    if not OUTLINE_PATH.exists():
        raise FileNotFoundError(f"Slide outline not found: {OUTLINE_PATH}")
    if not SPEAKER_NOTES_PATH.exists():
        raise FileNotFoundError(f"Speaker notes guide not found: {SPEAKER_NOTES_PATH}")

    outline = OUTLINE_PATH.read_text(encoding="utf-8")
    slides = parse_slide_outline(outline)
    notes = parse_speaker_notes(SPEAKER_NOTES_PATH.read_text(encoding="utf-8"))
    missing_notes = [item.key for item in slides if item.key not in notes]
    if missing_notes:
        raise ValueError(f"Speaker notes are missing slide sections: {missing_notes}")

    cells = load_notebook_figures()
    model_cv_series = load_model_cv_series()
    artist_gap_metrics = load_artist_gap_metrics()
    prs = Presentation()
    prs.slide_width = Inches(WIDTH)
    prs.slide_height = Inches(HEIGHT)
    project = re.search(r"(?m)^\*\*Project:\*\*\s*(.+)$", outline)
    prs.core_properties.title = plain_text(project.group(1)) if project else "Project Presentation"
    prs.core_properties.subject = "Machine learning project presentation"
    prs.core_properties.author = "Group 16"

    for item in slides:
        if item.number == "1":
            slide = add_cover(prs, item)
        else:
            slide = add_content_slide(prs, item, cells, model_cv_series, artist_gap_metrics)
        slide.notes_slide.notes_text_frame.text = notes[item.key]

    prs.save(OUTPUT_PATH)
    print(f"Created {OUTPUT_PATH}")
    timed_count = sum(slide.key.startswith("Slide ") for slide in slides)
    backup_count = len(slides) - timed_count
    print(f"Slides: {len(prs.slides)} ({timed_count} timed + {backup_count} backup)")


if __name__ == "__main__":
    build_deck()
