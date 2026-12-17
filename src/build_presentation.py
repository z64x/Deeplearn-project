"""Generate a minimalist, uncluttered 12-slide 16:9 PowerPoint presentation."""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIGURES_DIR = PROJECT_ROOT / "figures"
OUTPUT_PPTX = PROJECT_ROOT / "report" / "Gas_Sensor_Array_Drift_Presentation.pptx"

SLIDE_W = 13.333
SLIDE_H = 7.500
FONT_NAME = "Segoe UI"
TOTAL_SLIDES = 12

# Minimalist Editorial Palette
C_PAPER = RGBColor(0xF7, 0xF6, 0xF2)      # Warm off-white (Cover & Closing)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)      # Crisp white (Content slides - matches plots)
C_STONE = RGBColor(0xF5, 0xF5, 0xF4)      # Soft bottom explanation bar
C_SOFT_BG = RGBColor(0xF9, 0xFA, 0xFB)    # Subtle neutral surface
C_HAIRLINE = RGBColor(0xE5, 0xE7, 0xEB)   # Thin divider lines
C_BORDER_SOFT = RGBColor(0xD1, 0xD5, 0xDB)

C_NAVY = RGBColor(0x1E, 0x3A, 0x5F)       # Primary accent
C_CHARCOAL = RGBColor(0x1F, 0x29, 0x37)   # Primary text
C_SLATE = RGBColor(0x4B, 0x55, 0x63)      # Secondary text
C_MUTED = RGBColor(0x6B, 0x72, 0x80)      # Section tags
C_FAINT = RGBColor(0x9C, 0xA3, 0xAF)      # Slide counter

C_TEAL = RGBColor(0x0F, 0x76, 0x6E)       # Subtle positive/highlight
C_TEAL_TINT = RGBColor(0xF0, 0xFD, 0xFA)
C_AMBER = RGBColor(0xB4, 0x53, 0x09)      # Subtle warning/test highlight
C_AMBER_TINT = RGBColor(0xFF, 0xFB, 0xEB)
C_CORAL = RGBColor(0xB9, 0x1C, 0x1C)
C_CORAL_TINT = RGBColor(0xFE, 0xF2, 0xF2)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill_color: RGBColor | None = None,
    border_color: RGBColor | None = None,
    border_pt: float = 0.75,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    if rounded:
        try:
            shape.adjustments[0] = 0.04
        except Exception:
            pass
    if fill_color is not None:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()

    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    return shape


def add_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str = "",
    font_size: float = 12.0,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = C_CHARCOAL,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    margin_lr: float = 0.04,
    margin_tb: float = 0.02,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = 1.2
        r = p.add_run()
        r.text = text
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_bullets(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    items: list[tuple[str, str]],
    font_size: float = 11.5,
    lead_color: RGBColor = C_CHARCOAL,
    body_color: RGBColor = C_SLATE,
    space_after: float = 10.0,
    bullet_prefix: str = "— ",
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    for idx, (lead, rest) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.25

        if bullet_prefix:
            r0 = p.add_run()
            r0.text = bullet_prefix
            r0.font.name = FONT_NAME
            r0.font.size = Pt(font_size)
            r0.font.bold = False
            r0.font.color.rgb = C_NAVY

        if lead:
            r1 = p.add_run()
            r1.text = lead
            r1.font.name = FONT_NAME
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = lead_color

        if rest:
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_NAME
            r2.font.size = Pt(font_size)
            r2.font.bold = False
            r2.font.color.rgb = body_color
    return tb


def set_notes(slide, notes_text: str) -> None:
    slide.notes_slide.notes_text_frame.text = notes_text


def add_minimal_header(slide, slide_num: int, section_tag: str, title: str) -> None:
    set_slide_bg(slide, C_WHITE)
    add_textbox(
        slide,
        0.65,
        0.26,
        10.80,
        0.22,
        text=section_tag.upper(),
        font_size=9.0,
        bold=True,
        color=C_MUTED,
        margin_lr=0.0,
        margin_tb=0.0,
    )
    add_textbox(
        slide,
        0.65,
        0.48,
        11.10,
        0.46,
        text=title,
        font_size=22.0,
        bold=True,
        color=C_CHARCOAL,
        margin_lr=0.0,
        margin_tb=0.0,
    )
    add_textbox(
        slide,
        11.90,
        0.34,
        0.78,
        0.26,
        text=f"{slide_num:02d} / {TOTAL_SLIDES}",
        font_size=9.5,
        color=C_FAINT,
        align=PP_ALIGN.RIGHT,
        margin_lr=0.0,
        margin_tb=0.0,
    )
    add_rect(slide, 0.65, 1.04, 12.033, 0.012, fill_color=C_HAIRLINE)


def add_plain_explanation_bar(slide, explanation: str) -> None:
    """Compact bottom bar explaining the slide in plain, everyday terms."""
    bx, by, bw, bh = 0.65, 6.40, 12.033, 0.68
    add_rect(slide, bx, by, bw, bh, fill_color=C_STONE)
    add_rect(slide, bx, by, 0.045, bh, fill_color=C_NAVY)

    tb = slide.shapes.add_textbox(
        Inches(bx + 0.16), Inches(by + 0.06), Inches(bw - 0.28), Inches(bh - 0.12)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.0)
    tf.margin_bottom = Inches(0.0)

    p = tf.paragraphs[0]
    p.line_spacing = 1.18
    r1 = p.add_run()
    r1.text = "In plain terms: "
    r1.font.name = FONT_NAME
    r1.font.size = Pt(9.5)
    r1.font.bold = True
    r1.font.color.rgb = C_NAVY

    r2 = p.add_run()
    r2.text = explanation
    r2.font.name = FONT_NAME
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = C_SLATE


def add_clean_picture(
    slide,
    img_path: Path,
    box_x: float,
    box_y: float,
    box_w: float,
    box_h: float,
) -> None:
    """Place a figure directly on the white slide (no clunky box), aspect-ratio locked."""
    with Image.open(img_path) as im:
        px_w, px_h = im.size
    img_ratio = px_w / px_h
    if img_ratio > (box_w / box_h):
        draw_w = box_w
        draw_h = box_w / img_ratio
    else:
        draw_h = box_h
        draw_w = box_h * img_ratio
    draw_x = box_x + (box_w - draw_w) / 2.0
    draw_y = box_y + (box_h - draw_h) / 2.0
    slide.shapes.add_picture(
        str(img_path), Inches(draw_x), Inches(draw_y), Inches(draw_w), Inches(draw_h)
    )


def add_summary_strip(slide, text: str, y: float = 1.16) -> None:
    add_textbox(
        slide,
        0.65,
        y,
        12.033,
        0.34,
        text=text,
        font_size=11.0,
        color=C_SLATE,
        margin_lr=0.0,
        margin_tb=0.0,
    )


# ---------------------------------------------------------------------------
# 12 Minimalist Slides
# ---------------------------------------------------------------------------
def build_slide_01_cover(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_PAPER)
    add_rect(slide, 0.0, 0.0, 0.08, SLIDE_H, fill_color=C_NAVY)

    add_textbox(
        slide,
        0.95,
        1.45,
        11.20,
        0.28,
        text="DEEP LEARNING PROJECT · SECTION 2.6",
        font_size=10.5,
        bold=True,
        color=C_NAVY,
        margin_lr=0.0,
        margin_tb=0.0,
    )
    add_textbox(
        slide,
        0.95,
        1.92,
        11.40,
        1.45,
        text="Gas Sensor Array Drift\nClassifying Gases as Sensors Age",
        font_size=36.0,
        bold=True,
        color=C_CHARCOAL,
        margin_lr=0.0,
        margin_tb=0.0,
    )
    add_textbox(
        slide,
        0.95,
        3.56,
        10.60,
        0.72,
        text="Evaluating MLP, 1D-CNN, and UMAP across 36 months of chemical sensor measurements using chronological validation.",
        font_size=14.5,
        color=C_SLATE,
        margin_lr=0.0,
        margin_tb=0.0,
    )

    add_rect(slide, 0.95, 4.72, 11.40, 0.015, fill_color=C_BORDER_SOFT)

    stats = [
        ("13,910", "Measurements"),
        ("128 (16×8)", "Sensor features"),
        ("6 Gases · 10 Batches", "36-month span"),
        ("PyTorch + CUDA", "Reproducible pipeline"),
    ]
    sw = 2.75
    for idx, (val, lbl) in enumerate(stats):
        sx = 0.95 + idx * (sw + 0.13)
        add_textbox(slide, sx, 4.96, sw, 0.36, text=val, font_size=17.0, bold=True, color=C_NAVY, margin_lr=0.0, margin_tb=0.0)
        add_textbox(slide, sx, 5.34, sw, 0.28, text=lbl, font_size=10.5, color=C_MUTED, margin_lr=0.0, margin_tb=0.0)

    add_textbox(
        slide,
        0.95,
        6.50,
        11.40,
        0.32,
        text="GitHub Repository: https://github.com/z64x/Deeplearn-project",
        font_size=10.5,
        color=C_NAVY,
        margin_lr=0.0,
        margin_tb=0.0,
    )

    set_notes(
        slide,
        "Salut. Am facut proiectul 2.6, Gas Sensor Array Drift.\n"
        "Scopul este sa clasificam 6 gaze pe baza citirilor de la o retea de 16 senzori chimici.\n"
        "Dataset-ul a fost inregistrat de autori pe parcursul a 36 de luni, timp in care senzorii isi modifica raspunsul. "
        "In proiect am testat un MLP si inca doua extensii ca sa vedem cum se comporta modelele cand senzorii sufera acest drift.",
    )


def build_slide_02_problem(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_minimal_header(slide, 2, "Context & Motivation", "Why Do Gas Sensor Models Lose Accuracy Over Time?")

    cols = [
        (
            "01",
            "Electronic Nose",
            [
                ("16 MOX sensors ", "detect 6 gases in real time."),
                ("128 descriptors ", "capture steady-state and transient sensor curves."),
                ("Low cost & compact ", "compared to heavy lab spectrometers."),
            ],
        ),
        (
            "02",
            "Sensor Drift",
            [
                ("Physical aging ", "and contamination alter sensor conductance."),
                ("36-month span: ", "readings for the same gas shift across batches."),
                ("Distribution shift: ", "new test batches look different from old training data."),
            ],
        ),
        (
            "03",
            "Project Goals",
            [
                ("Honest testing: ", "compare Random CV vs. chronological batch CV."),
                ("Architecture test: ", "compare flat MLP against a 1D-CNN."),
                ("Dimensionality test: ", "evaluate UMAP (16-D) before classification."),
            ],
        ),
    ]

    cw = 3.75
    gap = 0.39
    for idx, (num, heading, bullets) in enumerate(cols):
        cx = 0.65 + idx * (cw + gap)
        add_textbox(slide, cx, 1.38, cw, 0.30, text=num, font_size=12.0, bold=True, color=C_NAVY, margin_lr=0.0, margin_tb=0.0)
        add_textbox(slide, cx, 1.70, cw, 0.38, text=heading, font_size=16.0, bold=True, color=C_CHARCOAL, margin_lr=0.0, margin_tb=0.0)
        add_rect(slide, cx, 2.16, 1.10, 0.025, fill_color=C_NAVY)
        add_bullets(slide, cx, 2.40, cw, 3.50, bullets, font_size=11.5, space_after=14.0)
        if idx < 2:
            add_rect(slide, cx + cw + gap / 2.0, 1.45, 0.012, 4.45, fill_color=C_HAIRLINE)

    add_plain_explanation_bar(
        slide,
        "Chemical sensors wear out over time and output shifted numbers for the same gas. We test how well neural networks handle those changing readings.",
    )

    set_notes(
        slide,
        "Senzorii de gaz MOX sunt ieftini si rapizi, dar in timp sufera de sensor drift: se uzeaza, se contamineaza si ajung sa dea valori diferite pentru acelasi gaz.\n"
        "Pentru un model de Machine Learning, asta inseamna ca datele noi din viitor nu mai arata la fel ca datele de antrenare.\n"
        "In proiect am urmarit 3 lucruri: diferenta intre validarea aleatorie si cea cronologica, comparatia MLP vs. 1D-CNN, si daca UMAP ajuta sau incurca.",
    )


def build_slide_03_dataset(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_minimal_header(slide, 3, "Dataset Overview", "13,910 Measurements Across 10 Uneven Time Batches")

    add_summary_strip(
        slide,
        "13,910 clean rows (0 NaNs)   ·   128 features (16 sensors × 8)   ·   Value range: [-23,661, +670,687]   ·   Toluene = 0 samples in Batches 3–5",
    )
    add_clean_picture(slide, FIGURES_DIR / "01_batch_class_distribution.png", 0.65, 1.62, 12.033, 4.62)

    add_plain_explanation_bar(
        slide,
        "Each row represents one gas measurement across 10 time periods. Some batches are tiny (161 rows) and Toluene is completely missing in Batches 3–5.",
    )

    set_notes(
        slide,
        "Dataset-ul are 13.910 masuratori curate, impartite in 10 batch-uri ordonate in timp (de la luna 1 la luna 36), cu 128 de caracteristici pe proba.\n"
        "Doua observatii din analiza: valorile brute sunt pe scari foarte diferite (-23.000 la +670.000), deci trebuie standardizate; "
        "batch-urile sunt inegale ca marime, iar Toluene lipseste complet din Batch-urile 3, 4 si 5.",
    )


def build_slide_04_sensor_drift(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_minimal_header(slide, 4, "Exploratory Analysis", "Sensor Signals Decay and Shift Across Batches 1–10")

    notes_left = [
        ("Steady Decay (B1 → B8)", "Mean steady-state responses drop sharply over time, compressing margins between gases."),
        ("Month-36 Jump (Batch 10)", "At Batch 10 (3,600 samples), sensor magnitudes rebound with high variance."),
        ("Train-Only Scaling", "Because raw values span 5+ orders of magnitude, StandardScaler is fitted strictly on past training batches."),
    ]
    for idx, (heading, desc) in enumerate(notes_left):
        ny = 1.38 + idx * 1.62
        add_textbox(slide, 0.65, ny, 3.90, 0.30, text=heading, font_size=13.0, bold=True, color=C_NAVY, margin_lr=0.0, margin_tb=0.0)
        add_textbox(slide, 0.65, ny + 0.34, 3.90, 1.00, text=desc, font_size=11.0, color=C_SLATE, margin_lr=0.0, margin_tb=0.0)
        if idx < 2:
            add_rect(slide, 0.65, ny + 1.44, 3.70, 0.012, fill_color=C_HAIRLINE)

    add_clean_picture(slide, FIGURES_DIR / "02_sensor_drift_over_batches.png", 4.78, 1.24, 7.90, 5.00)

    add_plain_explanation_bar(
        slide,
        "Even for the exact same gas, sensor readings drop through Batch 8 and jump back up in Batch 10. A model must adapt to this shift without seeing future data.",
    )

    set_notes(
        slide,
        "Aici am luat 4 senzori reprezentativi si am afisat media valorilor de la Batch 1 la Batch 10.\n"
        "Se vede cum semnalul scade treptat pana pe la Batch 8, iar in Batch 10 creste din nou brusc.\n"
        "Din cauza asta, standardizarea (StandardScaler) trebuie calculata doar pe batch-urile de antrenare, nu pe tot dataset-ul.",
    )


def build_slide_05_pca(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_minimal_header(slide, 5, "Feature Space Geometry", "2D PCA (68.6% Variance) Shows Both Gas Clusters and Batch Drift")

    add_summary_strip(
        slide,
        "Left: 6 gas classes form recognizable regions   ·   Right: Chronological batches (Batch 1 purple vs. Batch 10 yellow) visibly shift position",
    )
    add_clean_picture(slide, FIGURES_DIR / "03_pca_drift_visualization.png", 0.65, 1.62, 12.033, 4.62)

    add_plain_explanation_bar(
        slide,
        "Compressing all 128 sensor numbers into 2 dimensions shows that gases group together, yet newer batches (yellow) sit in different regions than older ones (purple).",
    )

    set_notes(
        slide,
        "Am facut o proiectie PCA in 2D, care pastreaza 68.6% din varianta datelor.\n"
        "In stanga, colorat pe gaze, clasele se disting relativ bine. In dreapta, aceleasi puncte colorate dupa batch arata ca batch-urile de la inceput (mov) sunt deplasate fata de cele de la final (galben).",
    )


def build_slide_06_validation(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_minimal_header(slide, 6, "Validation Protocol (Extension 2)", "Random CV Cheats With Future Data — Time-Based CV Is Honest")

    # Section A: Naive Random CV
    add_textbox(slide, 0.65, 1.24, 9.00, 0.30, text="Protocol A — Naive Random Stratified 5-Fold CV", font_size=13.5, bold=True, color=C_CHARCOAL, margin_lr=0.0, margin_tb=0.0)
    add_textbox(slide, 9.80, 1.26, 2.88, 0.26, text="Optimistic bias (~99.3%)", font_size=10.0, bold=True, color=C_AMBER, align=PP_ALIGN.RIGHT, margin_lr=0.0, margin_tb=0.0)

    fw, fgap = 2.24, 0.205
    for fi in range(5):
        fx = 0.65 + fi * (fw + fgap)
        is_te = fi == 4
        fc = C_AMBER_TINT if is_te else C_SOFT_BG
        bc = C_AMBER if is_te else C_BORDER_SOFT
        lbl = f"Fold {fi+1}: Test (20%)\nMixes Batches 1–10" if is_te else f"Fold {fi+1}: Train (80%)\nMixes Batches 1–10"
        add_rect(slide, fx, 1.64, fw, 0.80, fill_color=fc, border_color=bc, border_pt=0.9, rounded=True)
        add_textbox(slide, fx + 0.06, 1.68, fw - 0.12, 0.72, text=lbl, font_size=10.0, bold=is_te, color=C_AMBER if is_te else C_SLATE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)

    add_textbox(slide, 0.65, 2.54, 12.033, 0.30, text="Shuffling mixes old and aged sensors across train and test, allowing models to memorize batch-specific drift.", font_size=10.5, color=C_SLATE, margin_lr=0.0, margin_tb=0.0)

    add_rect(slide, 0.65, 3.04, 12.033, 0.012, fill_color=C_HAIRLINE)

    # Section B: Chronological Expanding-Window CV
    add_textbox(slide, 0.65, 3.24, 9.00, 0.30, text="Protocol B — Chronological Expanding-Window CV (Batches 1..t → t+1)", font_size=13.5, bold=True, color=C_NAVY, margin_lr=0.0, margin_tb=0.0)
    add_textbox(slide, 9.80, 3.26, 2.88, 0.26, text="Leakage-free evaluation", font_size=10.0, bold=True, color=C_TEAL, align=PP_ALIGN.RIGHT, margin_lr=0.0, margin_tb=0.0)

    cw, cgap = 0.99, 0.08
    for r_idx, (slbl, tr_end, te_b) in enumerate([("Step t = 1", 1, 2), ("Step t = 5", 5, 6), ("Step t = 9", 9, 10)]):
        ry = 3.72 + r_idx * 0.56
        add_textbox(slide, 0.65, ry, 1.15, 0.40, text=slbl, font_size=10.5, bold=True, color=C_CHARCOAL, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)
        for b in range(1, 11):
            cx = 1.98 + (b - 1) * (cw + cgap)
            if b <= tr_end:
                cf, cb, ct, bld, txt = C_TEAL_TINT, C_TEAL, C_TEAL, True, f"B{b} Train"
            elif b == te_b:
                cf, cb, ct, bld, txt = C_AMBER_TINT, C_AMBER, C_AMBER, True, f"B{b} Test"
            else:
                cf, cb, ct, bld, txt = C_SOFT_BG, C_HAIRLINE, C_FAINT, False, f"B{b}"
            add_rect(slide, cx, ry, cw, 0.40, fill_color=cf, border_color=cb, border_pt=0.8, rounded=True)
            add_textbox(slide, cx, ry, cw, 0.40, text=txt, font_size=9.0, bold=bld, color=ct, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0)

    add_textbox(
        slide,
        0.65,
        5.50,
        12.033,
        0.55,
        text="At each step t = 1..9, StandardScaler and UMAP are fitted strictly on past batches (1..t) and evaluated on unseen Batch t+1.",
        font_size=10.5,
        color=C_SLATE,
        margin_lr=0.0,
        margin_tb=0.0,
    )

    add_plain_explanation_bar(
        slide,
        "Random CV mixes all 36 months together, making the task artificially easy. Time-based CV trains only on the past to predict the next unseen batch.",
    )

    set_notes(
        slide,
        "Daca folosesti validare clasica Random 5-Fold CV, amesteci masuratorile din toate cele 10 batch-uri intre train si test. Modelul vede la antrenare date din toate perioadele si scoate 99.3%, dar asta nu reflecta realitatea.\n"
        "Asa ca am folosit validare cronologica (Expanding-Window CV): la fiecare pas antrenam doar pe batch-urile din trecut (1..t) si testam pe urmatorul batch (t+1), cu StandardScaler si UMAP ajustate strict pe train.",
    )


def build_slide_07_models(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_minimal_header(slide, 7, "Models & Extensions", "Three Deep Learning Pipelines Evaluated Under Identical Training Settings")

    models = [
        (
            "01 · MLP Baseline",
            "Flat 128-D feature vector",
            [
                ("Layers: ", "128 → 256 → 128 → 64 → 6 classes"),
                ("Blocks: ", "Linear + BatchNorm1d + ReLU + Dropout(0.3)"),
                ("Strength: ", "Global weights combine all 16 sensors simultaneously."),
            ],
        ),
        (
            "02 · 1D-CNN (Extension 1)",
            "Structured (8 channels × 16 sensors)",
            [
                ("Reshape: ", "Treats 16 sensors as a 1D sequence of 8-channel descriptors."),
                ("Conv layers: ", "3 Conv1d blocks (32 → 64 → 128, kernel=3) + BN + ReLU."),
                ("Pooling: ", "Concatenated AvgPool + MaxPool (256-D) → 64 → 6."),
            ],
        ),
        (
            "03 · UMAP + MLP (Extension 3)",
            "Non-linear 16-D manifold embedding",
            [
                ("Projection: ", "UMAP (n_components=16, k=15, min_dist=0.1)."),
                ("Leakage-free: ", "Fitted on train batches 1..t; .transform() on test t+1."),
                ("Classifier: ", "Same GasMLP architecture taking 16-D inputs."),
            ],
        ),
    ]

    cw, gap = 3.75, 0.39
    for idx, (mtitle, msub, bullets) in enumerate(models):
        cx = 0.65 + idx * (cw + gap)
        add_rect(slide, cx, 1.32, cw, 4.10, fill_color=C_SOFT_BG)
        add_rect(slide, cx, 1.32, cw, 0.04, fill_color=C_NAVY)
        add_textbox(slide, cx + 0.22, 1.52, cw - 0.44, 0.32, text=mtitle, font_size=14.0, bold=True, color=C_NAVY, margin_lr=0.0, margin_tb=0.0)
        add_textbox(slide, cx + 0.22, 1.86, cw - 0.44, 0.26, text=msub, font_size=10.5, italic=True, color=C_MUTED, margin_lr=0.0, margin_tb=0.0)
        add_bullets(slide, cx + 0.22, 2.30, cw - 0.44, 2.95, bullets, font_size=11.0, space_after=12.0)

    add_textbox(
        slide,
        0.65,
        5.68,
        12.033,
        0.42,
        text="Shared Optimization:   CrossEntropyLoss   ·   AdamW (lr = 1e-3, wd = 1e-4)   ·   CosineAnnealingLR (60 epochs)   ·   Early Stopping (patience = 12)   ·   Seed = 42",
        font_size=10.5,
        bold=True,
        color=C_SLATE,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
        margin_lr=0.0,
        margin_tb=0.0,
    )

    add_plain_explanation_bar(
        slide,
        "We trained three models the exact same way: a standard network (MLP), a convolutional network across the 16 sensors (1D-CNN), and an MLP fed with 16 UMAP features.",
    )

    set_notes(
        slide,
        "Am comparat 3 modele antrenate identic in PyTorch pe GPU: MLP Baseline (vector de 128 de valori), "
        "1D-CNN (rearanjeaza valorile ca 8 canale x 16 senzori si aplica 3 straturi Conv1d), si UMAP+MLP (comprima la 16 dimensiuni inainte de MLP).",
    )


def build_slide_08_umap(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_minimal_header(slide, 8, "Dimensionality Reduction (Extension 3)", "UMAP Separates Local Clusters in 2D — But Fragments Gases by Batch")

    add_summary_strip(
        slide,
        "Left: Local gas clusters are tightly separated in 2D   ·   Right: Each gas splits into separate batch islands, making out-of-sample projection fragile",
    )
    add_clean_picture(slide, FIGURES_DIR / "04_umap_2d_visualization.png", 0.65, 1.62, 12.033, 4.62)

    add_plain_explanation_bar(
        slide,
        "UMAP draws very clear maps of existing data, but because each time batch forms its own little island, projecting unseen future batches becomes unreliable.",
    )

    set_notes(
        slide,
        "In 2D, UMAP grupeaza clar probele din acelasi gaz la nivel local (stanga).\n"
        "Totusi, in dreapta se vede ca fiecare gaz este fragmentat pe batch-uri diferite, ceea ce explica de ce proiectarea unor batch-uri noi cu UMAP devine dificila.",
    )


def build_slide_09_random_vs_temporal(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_minimal_header(slide, 9, "Result 1 · Impact of Drift", "Chronological Validation Exposes a ~17 Percentage-Point Accuracy Drop")

    add_summary_strip(
        slide,
        "MLP: 99.3% (Random) → 82.6% (Temporal)   |   1D-CNN: 99.4% → 81.9%   |   UMAP + MLP: 71.8% Mean / 67.1% Pooled",
    )
    add_clean_picture(slide, FIGURES_DIR / "05_random_vs_temporal_cv.png", 0.65, 1.62, 12.033, 4.62)

    add_plain_explanation_bar(
        slide,
        "Blue bars (random split) look almost 100% accurate because they leak future drift. Orange bars show true accuracy on unseen future batches (~82% for MLP and 1D-CNN).",
    )

    set_notes(
        slide,
        "Pe Random 5-Fold CV, atat MLP cat si 1D-CNN trec de 99.3% acuratete.\n"
        "Cand trecem la validarea cronologica, acuratetea medie scade cu ~17 puncte procentuale: 82.6% pentru MLP, 81.9% pentru 1D-CNN si 71.8% pentru UMAP+MLP.",
    )


def build_slide_10_per_batch(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_minimal_header(slide, 10, "Result 2 · Per-Batch Performance", "1D-CNN Leads on Batches 3 & 9; MLP Holds Best on Month-36 Batch 10")

    add_summary_strip(
        slide,
        "1D-CNN peaks at B3 (93.9%) & B9 (81.1%)   ·   All models dip at B6 when Toluene returns   ·   MLP wins Batch 10 (77.3% vs. 67.9% CNN) & Pooled Acc (80.3%)",
    )
    add_clean_picture(slide, FIGURES_DIR / "06_temporal_accuracy_per_batch.png", 0.65, 1.62, 12.033, 4.62)

    add_plain_explanation_bar(
        slide,
        "Tracking accuracy batch by batch shows an expected dip at Batch 6 (when Toluene returns after 3 absent batches) and confirms MLP handles late-stage Batch 10 drift best.",
    )

    set_notes(
        slide,
        "Pe fiecare batch de test de la 2 la 10: 1D-CNN scoate cel mai bun scor pe Batch 3 (93.9%) si Batch 9 (81.1%).\n"
        "La Batch 6 toate modelele scad (MLP la 76.7%) pentru ca reapare Toluene dupa ce a lipsit din Batch-urile 3, 4 si 5.\n"
        "Pe Batch 10 (cel mai mare si cel mai indepartat in timp, 3.600 de probe), MLP rezista cel mai bine cu 77.3%, fata de 67.9% la 1D-CNN.",
    )


def build_slide_11_confusion(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_minimal_header(slide, 11, "Result 3 · Class-Level Errors", "Ethylene & Acetone Stay Reliable; Toluene Confuses With Acetaldehyde")

    add_summary_strip(
        slide,
        "Stable under drift (MLP): Ethylene 95.0% · Acetone 92.8% · Ammonia 90.2%   |   Dominant error: 37.0% of Toluene misclassified as Acetaldehyde",
    )
    add_clean_picture(slide, FIGURES_DIR / "07_confusion_matrices_temporal.png", 0.65, 1.62, 12.033, 4.62)

    add_plain_explanation_bar(
        slide,
        "These grids show true gases (rows) vs. predicted gases (columns). Most mistakes come from Toluene being confused with Acetaldehyde after missing in Batches 3–5.",
    )

    set_notes(
        slide,
        "Din matricile de confuzie se vede ca Ethylene (95%), Acetone (92.8%) si Ammonia (90.2%) sunt clasificate bine in continuare.\n"
        "Cele mai multe greseli apar la Toluene: 37% din probele de Toluene sunt clasificate ca Acetaldehyde, din cauza lipsei Toluene din Batch-urile 3-5 si a suprapunerii raspunsurilor dupa drift.",
    )


def build_slide_12_closing(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_PAPER)
    add_rect(slide, 0.0, 0.0, 0.08, SLIDE_H, fill_color=C_NAVY)

    add_textbox(slide, 0.95, 0.50, 10.00, 0.24, text="CONCLUSIONS & NEXT STEPS", font_size=9.5, bold=True, color=C_MUTED, margin_lr=0.0, margin_tb=0.0)
    add_textbox(slide, 0.95, 0.76, 11.00, 0.48, text="Key Takeaways & Future Directions", font_size=24.0, bold=True, color=C_CHARCOAL, margin_lr=0.0, margin_tb=0.0)
    add_textbox(slide, 11.90, 0.56, 0.78, 0.26, text=f"12 / {TOTAL_SLIDES}", font_size=9.5, color=C_FAINT, align=PP_ALIGN.RIGHT, margin_lr=0.0, margin_tb=0.0)
    add_rect(slide, 0.95, 1.36, 11.43, 0.015, fill_color=C_BORDER_SOFT)

    # Left Column
    add_textbox(slide, 0.95, 1.66, 5.30, 0.34, text="What We Found", font_size=15.0, bold=True, color=C_NAVY, margin_lr=0.0, margin_tb=0.0)
    add_bullets(
        slide,
        0.95,
        2.14,
        5.30,
        3.50,
        [
            ("Chronological CV is essential: ", "random splits overestimate accuracy by ~17 percentage points."),
            ("GasMLP leads overall: ", "82.6% mean / 80.3% pooled accuracy, holding 77.3% on Batch 10."),
            ("Out-of-sample UMAP hurts: ", "drops pooled accuracy to 67.1% under covariate shift."),
        ],
        font_size=12.0,
        space_after=14.0,
    )

    add_rect(slide, 6.66, 1.72, 0.015, 3.85, fill_color=C_BORDER_SOFT)

    # Right Column
    add_textbox(slide, 7.05, 1.66, 5.30, 0.34, text="How to Improve Next", font_size=15.0, bold=True, color=C_NAVY, margin_lr=0.0, margin_tb=0.0)
    add_bullets(
        slide,
        7.05,
        2.14,
        5.30,
        3.50,
        [
            ("Test-Time BatchNorm: ", "update running statistics on unlabeled target batches."),
            ("Domain Adaptation: ", "align feature distributions across batches (DANN / CORAL)."),
            ("Recency Weighting: ", "prioritize newer calibration batches over stale early data."),
        ],
        font_size=12.0,
        space_after=14.0,
    )

    add_rect(slide, 0.95, 5.95, 11.43, 0.015, fill_color=C_BORDER_SOFT)
    add_textbox(
        slide,
        0.95,
        6.16,
        11.43,
        0.34,
        text="Thank you for listening — Questions & Discussion",
        font_size=13.5,
        bold=True,
        color=C_CHARCOAL,
        margin_lr=0.0,
        margin_tb=0.0,
    )
    add_textbox(
        slide,
        0.95,
        6.52,
        11.43,
        0.30,
        text="Source Code, Notebooks & Technical Report: https://github.com/z64x/Deeplearn-project",
        font_size=10.5,
        color=C_NAVY,
        margin_lr=0.0,
        margin_tb=0.0,
    )

    set_notes(
        slide,
        "Ca rezumat: validarea cronologica e necesara ca sa vezi performanta reala (~82%, nu 99%); "
        "MLP-ul simplu pe toate cele 128 de caracteristici a fost cel mai bun per total (82.6% medie / 80.3% agregat); "
        "iar UMAP scade performanta la 67.1% agregat sub drift. Pe viitor, adaptarea statisticilor de BatchNorm pe date noi fara etichete sau Domain Adaptation ar imbunatati rezultatele. Multumesc!",
    )


def build_presentation() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    build_slide_01_cover(prs)
    build_slide_02_problem(prs)
    build_slide_03_dataset(prs)
    build_slide_04_sensor_drift(prs)
    build_slide_05_pca(prs)
    build_slide_06_validation(prs)
    build_slide_07_models(prs)
    build_slide_08_umap(prs)
    build_slide_09_random_vs_temporal(prs)
    build_slide_10_per_batch(prs)
    build_slide_11_confusion(prs)
    build_slide_12_closing(prs)

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    print(f"Saved minimalist presentation ({len(prs.slides)} slides) to: {OUTPUT_PPTX}")
    return OUTPUT_PPTX


if __name__ == "__main__":
    build_presentation()
