import base64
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
    cell = cells.get(cell_id)
    if cell is None:
        raise ValueError(f"Notebook cell {cell_id!r} was not found.")
    for output in cell.get("outputs", []):
        image = output.get("data", {}).get("image/png")
        if image:
            if isinstance(image, list):
                image = "".join(image)
            return base64.b64decode(image)
    raise ValueError(f"Notebook cell {cell_id!r} has no saved PNG figure.")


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
    if len(headers) == 4:
        widths = [2.25, 2.85, 1.65, w - 6.75]
        for index, width in enumerate(widths):
            table.columns[index].width = Inches(width)
    elif len(headers) == 5:
        widths = [1.7, 1.35, 1.35, 1.4, w - 5.8]
        for index, width in enumerate(widths):
            table.columns[index].width = Inches(width)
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


def add_content_slide(prs, item, cells):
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

    if item.table_rows and item.figure_cell:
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
            slide = add_content_slide(prs, item, cells)
        slide.notes_slide.notes_text_frame.text = notes[item.key]

    prs.save(OUTPUT_PATH)
    print(f"Created {OUTPUT_PATH}")
    timed_count = sum(slide.key.startswith("Slide ") for slide in slides)
    backup_count = len(slides) - timed_count
    print(f"Slides: {len(prs.slides)} ({timed_count} timed + {backup_count} backup)")


if __name__ == "__main__":
    build_deck()
