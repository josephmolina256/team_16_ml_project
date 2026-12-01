import base64
import json
import re
from io import BytesIO
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = ROOT / "spotify_model_training.ipynb"
MARKDOWN_PATH = ROOT / "FINAL_PRESENTATION.md"
OUTPUT_PATH = ROOT / "FINAL_PRESENTATION.pptx"

WIDTH = 13.333
HEIGHT = 7.5
FONT = "Aptos"
NAVY = RGBColor(25, 45, 70)
TEAL = RGBColor(31, 137, 132)
ORANGE = RGBColor(235, 143, 67)
INK = RGBColor(42, 52, 65)
MUTED = RGBColor(102, 113, 127)
PAPER = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)
PALE_TEAL = RGBColor(226, 243, 241)
PALE_ORANGE = RGBColor(252, 240, 227)
PALE_BLUE = RGBColor(232, 239, 247)
PALE_RED = RGBColor(249, 231, 228)


def load_notebook_figures():
    if not NOTEBOOK_PATH.exists():
        raise FileNotFoundError(f"Executed notebook not found: {NOTEBOOK_PATH}")
    notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
    return {cell.get("id"): cell for cell in notebook["cells"]}


def load_slide_notes():
    if not MARKDOWN_PATH.exists():
        raise FileNotFoundError(f"Presentation outline not found: {MARKDOWN_PATH}")
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")
    headings = list(re.finditer(r"(?m)^## .+$", markdown))
    notes = []
    for index, heading in enumerate(headings):
        title = heading.group()
        if not (title.startswith("## Slide ") or title.startswith("## Backup Slide A:")):
            continue
        end = headings[index + 1].start() if index + 1 < len(headings) else len(markdown)
        notes.append(markdown[heading.start():end].strip())
    return notes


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


def add_bullets(slide, x, y, w, h, items, size=17, color=INK, gap=9):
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
        paragraph.font.color.rgb = color
        paragraph.space_after = Pt(gap)
        paragraph.level = 0
    return shape


def add_card(slide, x, y, w, h, heading, body, fill=WHITE, accent=TEAL,
             heading_size=17, body_size=14):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = RGBColor(222, 228, 235)
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    frame.margin_left = Inches(0.18)
    frame.margin_right = Inches(0.16)
    frame.margin_top = Inches(0.12)
    frame.margin_bottom = Inches(0.1)
    title = frame.paragraphs[0]
    title.text = heading
    title.font.name = FONT
    title.font.size = Pt(heading_size)
    title.font.bold = True
    title.font.color.rgb = accent
    paragraph = frame.add_paragraph()
    paragraph.text = body
    paragraph.font.name = FONT
    paragraph.font.size = Pt(body_size)
    paragraph.font.color.rgb = INK
    paragraph.space_before = Pt(5)
    return shape


def add_stat_card(slide, x, y, w, h, label, value, note, fill=PALE_BLUE):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    frame.margin_left = Inches(0.17)
    frame.margin_right = Inches(0.15)
    frame.margin_top = Inches(0.11)
    frame.margin_bottom = Inches(0.08)
    p = frame.paragraphs[0]
    p.text = label.upper()
    p.font.name = FONT
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = MUTED
    p = frame.add_paragraph()
    p.text = value
    p.font.name = FONT
    p.font.size = Pt(27)
    p.font.bold = True
    p.font.color.rgb = NAVY
    p.space_before = Pt(1)
    p = frame.add_paragraph()
    p.text = note
    p.font.name = FONT
    p.font.size = Pt(11)
    p.font.color.rgb = INK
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


def add_table(slide, x, y, w, h, headers, rows, widths=None, font_size=12):
    table_shape = slide.shapes.add_table(
        len(rows) + 1, len(headers),
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    table = table_shape.table
    if widths:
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
                paragraph.font.size = Pt(font_size if row_index else font_size - 0.5)
                paragraph.font.bold = row_index == 0
                paragraph.font.color.rgb = WHITE if row_index == 0 else INK
    return table_shape


def new_slide(prs, title, number, speaker, duration, source=""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER
    band = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(WIDTH), Inches(0.12),
    )
    band.fill.solid()
    band.fill.fore_color.rgb = TEAL
    band.line.fill.background()
    add_text(slide, 0.58, 0.33, 12.1, 0.55, title, size=28, color=NAVY, bold=True)
    if source:
        add_text(slide, 0.62, 6.84, 12.0, 0.18, f"Source: {source}", size=8, color=MUTED)
    add_text(
        slide, 0.62, 7.08, 12.0, 0.2,
        f"Slide {number}  |  {speaker}  |  {duration}",
        size=9, color=MUTED,
    )
    return slide


def build_deck():
    cells = load_notebook_figures()
    slide_notes = load_slide_notes()
    prs = Presentation()
    prs.slide_width = Inches(WIDTH)
    prs.slide_height = Inches(HEIGHT)
    prs.core_properties.title = "Predicting Spotify Track Popularity from Audio Features"
    prs.core_properties.subject = "Machine learning project presentation"
    prs.core_properties.author = "Group 16"

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.48), Inches(0.16), Inches(3.55),
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()
    add_text(
        slide, 1.25, 1.75, 10.9, 1.35,
        "Predicting Spotify Track Popularity",
        size=38, color=WHITE, bold=True,
    )
    add_text(
        slide, 1.28, 3.2, 10.7, 0.72,
        "Can ten audio descriptors predict a track's popularity score?",
        size=23, color=RGBColor(211, 226, 236),
    )
    add_text(
        slide, 1.3, 5.1, 10.5, 0.7,
        "Joseph Molina  |  Dale Bittner  |  Adrian Pelaez  |  Vivian Rincon Dib  |  Hector Borjas",
        size=15, color=WHITE,
    )
    add_text(
        slide, 1.3, 6.12, 10.5, 0.35,
        "December 2, 2026  •  9:45 a.m.",
        size=14, color=RGBColor(211, 226, 236),
    )
    add_text(slide, 1.3, 7.08, 11.0, 0.2, "Slide 1  |  Joseph Molina  |  0:30", size=9, color=RGBColor(211, 226, 236))

    slide = new_slide(prs, "Which question are we answering?", 2, "Joseph Molina", "1:30")
    add_card(
        slide, 0.7, 1.55, 5.8, 3.8, "Original question: genre classification",
        "114 genre labels. Initial KNN result: 11.1% accuracy and 0.112 macro F1; uniform guessing is about 0.9%. Fine-grained classification was difficult.",
        fill=PALE_BLUE, accent=NAVY, heading_size=20, body_size=18,
    )
    add_card(
        slide, 6.83, 1.55, 5.8, 3.8, "Current question: popularity regression",
        "Predict a Spotify popularity score from 0 to 100 using ten audio features. Regression is more directly aligned with the project's chosen question.",
        fill=PALE_TEAL, accent=TEAL, heading_size=20, body_size=18,
    )
    add_text(
        slide, 0.9, 5.75, 11.5, 0.55,
        "These metrics measure different tasks and must not be compared numerically.",
        size=18, color=NAVY, bold=True, align=PP_ALIGN.CENTER,
    )

    slide = new_slide(prs, "Dataset and model-ready matrix", 3, "Adrian Pelaez", "1:30", "Notebook Section 2")
    add_stat_card(slide, 0.75, 1.5, 5.7, 1.75, "Source dataset", "114,000", "rows across 22 columns", PALE_BLUE)
    add_stat_card(slide, 6.85, 1.5, 5.7, 1.75, "After track deduplication", "89,741", "unique track IDs", PALE_TEAL)
    add_stat_card(slide, 0.75, 3.55, 5.7, 1.75, "Inputs", "10 audio features", "metadata and identifiers excluded", PALE_TEAL)
    add_stat_card(slide, 6.85, 3.55, 5.7, 1.75, "Repeated IDs", "16,641", "40,900 source rows; 720 IDs have conflicting popularity", PALE_ORANGE)
    add_text(slide, 0.9, 5.75, 11.5, 0.48, "No exact duplicate rows; missing values occur only in excluded metadata.", size=15, color=INK, align=PP_ALIGN.CENTER)

    slide = new_slide(prs, "Popularity: broad range, limited audio signal", 4, "Dale Bittner", "1:30", "Notebook Sections 2 and 4")
    add_picture_fit(slide, figure_bytes(cells, "0ef04eba"), 0.5, 1.35, 7.8, 4.9)
    add_stat_card(slide, 8.55, 1.55, 3.9, 1.25, "Mean / median", "33.24 / 35", "popularity points", PALE_BLUE)
    add_stat_card(slide, 8.55, 3.05, 3.9, 1.25, "Standard deviation", "22.31", "scores range from 0 to 100", PALE_TEAL)
    add_bullets(
        slide, 8.6, 4.65, 3.8, 1.2,
        ["14.1% of source tracks score 0.", "Genre medians range from 0 to 66; genre is descriptive, not an input."],
        size=13, gap=5,
    )

    slide = new_slide(prs, "Audio-feature relationships are weak", 5, "Dale Bittner", "2:00", "Notebook Section 4")
    add_picture_fit(slide, figure_bytes(cells, "a1b2c3d9"), 0.45, 1.4, 7.6, 4.95)
    add_bullets(
        slide, 8.25, 1.55, 4.45, 4.75,
        [
            "Largest absolute Pearson correlation: instrumentalness, r = -0.0951.",
            "Duration and tempo rank highest by mutual information (about 0.446 and 0.444).",
            "Correlation and mutual information describe association, not causation or guaranteed held-out performance.",
        ],
        size=17, gap=15,
    )

    slide = new_slide(prs, "Data preparation and evaluation design", 6, "Adrian Pelaez", "1:30", "Notebook Sections 5-7 and 10-11")
    flow = [
        ("Source", "114,000 rows"),
        ("Deduplicate", "89,741 unique tracks"),
        ("Reserve holdout", "17,949 tracks"),
        ("Development", "10,000-track sample"),
    ]
    x_positions = [0.55, 3.75, 6.95, 10.15]
    for index, (heading, body) in enumerate(flow):
        add_card(slide, x_positions[index], 1.55, 2.6, 1.55, heading, body, fill=PALE_BLUE if index % 2 == 0 else PALE_TEAL, heading_size=15, body_size=14)
        if index < len(flow) - 1:
            add_text(slide, x_positions[index] + 2.62, 2.05, 0.48, 0.35, "→", size=22, color=TEAL, bold=True, align=PP_ALIGN.CENTER)
    add_card(
        slide, 0.8, 3.55, 11.7, 2.25, "Leakage-safe development protocol",
        "Five-fold StratifiedKFold on popularity deciles (seed 42); preprocessing fits inside each fold. The earlier 8,000/2,000 split is preliminary. Models were selected using development data, then finalists and baseline were scored once on the locked holdout.",
        fill=WHITE, accent=NAVY, heading_size=18, body_size=17,
    )
    add_text(slide, 1.0, 6.0, 11.2, 0.45, "Keep duration extremes; compare raw duration with log1p(duration_ms). No track IDs cross the holdout boundary.", size=14, color=INK, align=PP_ALIGN.CENTER)

    slide = new_slide(prs, "Model families and evaluation metrics", 7, "Hector Borjas", "1:30", "Notebook Sections 3 and 7-10")
    add_card(slide, 0.65, 1.5, 3.85, 3.75, "Baseline and linear", "Mean baseline\nRidge regression\nDegree-2 Polynomial Ridge", fill=PALE_BLUE, heading_size=19, body_size=17)
    add_card(slide, 4.75, 1.5, 3.85, 3.75, "Neighbors and trees", "KNN Regressor\nDecision Tree\nRandom Forest", fill=PALE_TEAL, heading_size=19, body_size=17)
    add_card(slide, 8.85, 1.5, 3.85, 3.75, "Kernel and neural", "RBF SVR\nSmall MLP (ReLU)\nSmall MLP (tanh)", fill=PALE_ORANGE, heading_size=19, body_size=17)
    add_text(slide, 0.9, 5.65, 11.5, 0.72, "MAE is typical error in popularity points. RMSE penalizes larger misses; R-squared summarizes variance explained. Tolerance rates are not classification accuracy.", size=16, color=NAVY, bold=True, align=PP_ALIGN.CENTER)

    slide = new_slide(prs, "Final holdout results", 8, "Vivian Rincon Dib", "3:00", "Notebook Section 11; selection criteria in Section 10")
    add_table(
        slide, 0.55, 1.48, 7.9, 3.9,
        ["Model", "CV MAE", "Holdout MAE", "RMSE", "R²"],
        [
            ["Random Forest", "15.347", "15.302", "19.202", "0.1303"],
            ["RBF SVR", "15.577", "15.537", "19.741", "0.0809"],
            ["KNN", "15.651", "15.354", "19.636", "0.0906"],
            ["Mean baseline", "17.241", "17.235", "20.591", "~0"],
        ],
        widths=[2.5, 1.25, 1.55, 1.35, 1.25],
        font_size=13,
    )
    add_picture_fit(slide, figure_bytes(cells, "d7a8b9c3"), 8.65, 1.35, 4.2, 2.5)
    add_card(
        slide, 8.8, 4.0, 3.95, 1.75, "Main result",
        "Random Forest lowered holdout MAE by 1.933 points (about 11.2%) versus the mean baseline.",
        fill=PALE_TEAL, accent=TEAL, heading_size=17, body_size=14,
    )

    slide = new_slide(prs, "Optimization: small gains, same core settings", 9, "Hector Borjas", "2:00", "Notebook Sections 10-11")
    add_bullets(
        slide, 0.65, 1.5, 5.5, 4.85,
        [
            "Two settings per finalist, both raw and log duration, ranked by five-fold development MAE.",
            "Selected: Random Forest depth=None/leaf=2; SVR C=10/gamma=scale; KNN k=15/distance.",
            "Log duration changed CV MAE only slightly: SVR 15.621 → 15.577; KNN 15.652 → 15.651.",
            "Random Forest raw duration was slightly better: 15.347 vs. 15.348.",
        ],
        size=15, gap=12,
    )
    add_picture_fit(slide, figure_bytes(cells, "c3d4e5f7"), 6.45, 1.45, 6.25, 4.6)

    slide = new_slide(prs, "Generalization and limitations", 10, "Vivian Rincon Dib", "2:00", "Notebook Sections 10-11")
    add_picture_fit(slide, figure_bytes(cells, "c3d4e5f9"), 0.45, 1.45, 7.2, 4.55)
    add_bullets(
        slide, 7.9, 1.55, 4.75, 4.85,
        [
            "Training R² is much higher than CV R² for Random Forest and KNN; the Decision Tree has negative CV R².",
            "Random Forest MAE by holdout range: 24.063 at low scores, 5.308 for scores 26-40, and 26.515 at high scores.",
            "Popularity also reflects promotion, exposure, playlists, artist recognition, and time; audio-only inputs miss these factors.",
            "Holdout R² = 0.1303: modest predictive signal, not musical quality or causation.",
        ],
        size=14, gap=9,
    )

    slide = new_slide(prs, "Conclusion: partly predictable, far from fully explained", 11, "Joseph Molina", "1:00", "Notebook Sections 11-12")
    add_text(slide, 0.85, 1.55, 5.7, 1.25, "15.302", size=52, color=TEAL, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 0.85, 2.72, 5.7, 0.5, "Random Forest holdout MAE", size=19, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 6.8, 1.55, 5.7, 1.25, "17.235", size=52, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 6.8, 2.72, 5.7, 0.5, "Mean-baseline holdout MAE", size=19, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_card(
        slide, 1.05, 4.0, 11.2, 1.65, "Interpretation",
        "Audio features provide modest predictive signal (R² = 0.1303). Errors remain high at popularity extremes; popularity is influenced by more than sound.",
        fill=PALE_BLUE, accent=NAVY, heading_size=18, body_size=17,
    )

    slide = new_slide(prs, "Questions", 12, "Joseph Molina (moderator)", "2:00", "Backup comparison on the next slide")
    add_text(slide, 1.3, 2.05, 10.7, 1.0, "Thank you", size=44, color=TEAL, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 1.5, 3.25, 10.3, 0.9, "Questions and discussion", size=28, color=NAVY, align=PP_ALIGN.CENTER)
    add_text(slide, 1.5, 4.55, 10.3, 0.75, "Backup Slide A contains settings and CV results for every model.", size=17, color=INK, align=PP_ALIGN.CENTER)

    slide = new_slide(prs, "Backup Slide A: full model comparison", "A", "Q&A reference", "Not timed", "Notebook Sections 7 and 10")
    add_table(
        slide, 0.38, 1.32, 12.55, 5.25,
        ["Model", "Main settings", "OOF MAE", "CV R²", "Takeaway"],
        [
            ["Random Forest", "100 trees; depth=None; leaf=2", "15.347", "0.1228", "Best CV MAE; train/CV gap."],
            ["RBF SVR", "C=10; epsilon=2; gamma=scale", "15.621", "0.0709", "CV finalist."],
            ["KNN", "k=15; distance weighting", "15.652", "0.0641", "CV finalist; train fit did not generalize."],
            ["MLP (tanh)", "64/32; alpha=1e-4", "15.936", "0.0808", "Best MLP; modest gain."],
            ["MLP (ReLU)", "64/32; alpha=1e-4", "15.957", "0.0739", "Similar to tanh."],
            ["Polynomial Ridge", "Degree 2; alpha=10", "16.163", "0.0598", "Better than baseline."],
            ["Ridge", "alpha=1", "16.722", "0.0287", "Small baseline gain."],
            ["Mean baseline", "Predict training mean", "17.241", "~0", "Reference."],
            ["Decision Tree", "Default depth/leaf; seed 42", "20.884", "-0.7285", "Worse than baseline."],
        ],
        widths=[1.8, 3.15, 1.15, 1.15, 5.3],
        font_size=10,
    )

    if len(slide_notes) != len(prs.slides):
        raise ValueError(
            f"Expected notes for {len(prs.slides)} slides, found {len(slide_notes)} Markdown sections."
        )
    for slide, notes in zip(prs.slides, slide_notes):
        slide.notes_slide.notes_text_frame.text = notes

    prs.save(OUTPUT_PATH)
    print(f"Created {OUTPUT_PATH}")
    print(f"Slides: {len(prs.slides)} (12 timed slides + 1 backup slide)")


if __name__ == "__main__":
    build_deck()
