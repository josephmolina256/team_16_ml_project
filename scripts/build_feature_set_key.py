from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT / "FEATURE_SET_KEY.pptx"

NAVY = RGBColor(25, 45, 70)
TEAL = RGBColor(31, 137, 132)
INK = RGBColor(42, 52, 65)
MUTED = RGBColor(102, 113, 127)
PAPER = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)


def set_cell(cell, text, *, fill, color, size, bold=False, align=PP_ALIGN.LEFT):
    cell.text = text
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill
    cell.margin_left = Inches(0.13)
    cell.margin_right = Inches(0.13)
    cell.margin_top = Inches(0.08)
    cell.margin_bottom = Inches(0.06)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.text_frame.word_wrap = True
    for paragraph in cell.text_frame.paragraphs:
        paragraph.alignment = align
        paragraph.font.name = "Aptos"
        paragraph.font.size = Pt(size)
        paragraph.font.bold = bold
        paragraph.font.color.rgb = color


def add_text(slide, x, y, w, h, value, *, size, color, bold=False):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    paragraph = frame.paragraphs[0]
    paragraph.text = value
    paragraph.font.name = "Aptos"
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color
    return shape


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER

    band = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.13),
    )
    band.fill.solid()
    band.fill.fore_color.rgb = TEAL
    band.line.fill.background()

    add_text(slide, 0.62, 0.42, 12.0, 0.58, "Feature Set Key", size=30, color=NAVY, bold=True)
    add_text(
        slide, 0.65, 1.08, 12.0, 0.34,
        "Models use only the feature sets supported by their registry entry.",
        size=14, color=MUTED,
    )

    headers = ["Feature set", "What it contains", "Preprocessing"]
    rows = [
        [
            "Audio",
            "Ten Spotify audio features: danceability, energy, loudness, speechiness, acousticness, instrumentalness, liveness, valence, tempo, and duration.",
            "Numeric median imputation and standard scaling. Some runs use log1p(duration).",
        ],
        [
            "Structured",
            "Audio features plus explicit, key, mode, and time_signature.",
            "Audio is imputed and scaled. The four categorical fields are imputed and one-hot encoded.",
        ],
        [
            "Text",
            "track_name, artists, and album_name, tested separately and together.",
            "Word or character TF-IDF vectorization. Text is not one-hot encoded.",
        ],
        [
            "Combined",
            "Structured features plus track, artist, and album text.",
            "Structured preprocessing and TF-IDF are both applied.",
        ],
    ]

    table_shape = slide.shapes.add_table(
        len(rows) + 1, len(headers), Inches(0.62), Inches(1.62), Inches(12.08), Inches(4.38),
    )
    table = table_shape.table
    widths = (1.75, 5.05, 5.28)
    for index, width in enumerate(widths):
        table.columns[index].width = Inches(width)
    for r, values in enumerate([headers] + rows):
        for c, value in enumerate(values):
            if r == 0:
                set_cell(table.cell(r, c), value, fill=NAVY, color=WHITE, size=14, bold=True)
            else:
                set_cell(
                    table.cell(r, c), value,
                    fill=WHITE if r % 2 else RGBColor(237, 242, 246),
                    color=TEAL if c == 0 else INK,
                    size=13 if c else 15,
                    bold=(c == 0),
                )

    note = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.62), Inches(6.20), Inches(12.08), Inches(0.72),
    )
    note.fill.solid()
    note.fill.fore_color.rgb = RGBColor(231, 242, 241)
    note.line.fill.background()
    add_text(
        slide, 0.82, 6.34, 11.68, 0.42,
        "Popularity ranks candidate genres and appears only in separate diagnostics. track_id is a grouping key, not a predictor.",
        size=12, color=NAVY,
    )

    prs.core_properties.title = "Spotify Classification Feature Set Key"
    prs.core_properties.subject = "Audio, structured, text, and combined feature sets"
    prs.core_properties.author = "Group 16"
    prs.save(OUTPUT_PATH)
    print(f"Created {OUTPUT_PATH}")


if __name__ == "__main__":
    build()
