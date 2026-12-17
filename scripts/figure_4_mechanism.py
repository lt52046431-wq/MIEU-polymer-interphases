"""Figure 4. From condition-bound evidence to mechanism-discriminating materials design.

Run python figure_4_mechanism.py to export PDF, editable SVG and 600 dpi PNG.
Use --formats svg pdf png tiff --dpi 600 --outdir out for other exports.
Positions are in tenths of a millimetre relative to each panel's top left.
All signatures are predictions. The matrix is a proposed experimental design.
Requires Python 3.8+ and Matplotlib 3.6+.
"""

import argparse
import re
from io import StringIO
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, fontManager
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as VectorPath
from matplotlib.textpath import TextToPath


STEM = "figure_4_mechanism"
TITLE = "From condition-bound evidence to mechanism-discriminating materials design"
DESCRIPTION = (
    "Proposed decision architecture for Li | PEO–LiTFSI. Three competing hypotheses "
    "predict different signatures. Specialist models screen formulations. One-factor "
    "controls and orthogonal measurements guide advancement, further experiments or "
    "rejection. The LLM coordinates retrieval, tool use and evidence updates."
)
EXTENSIONS = {"svg": ".svg", "pdf": ".pdf", "png": ".png", "tiff": ".tiff"}
WIDTH_MM = 178
HEIGHT_MM = 116
WIDTH, HEIGHT = WIDTH_MM * 10, HEIGHT_MM * 10
TOP, PANEL_HEIGHT, MARGIN, GAP = 85, 810, 25, 34
FOOTER_HEIGHT = 150
FOOTER_TOP = HEIGHT - FOOTER_HEIGHT - 16
CARD, MATRIX, PAD = 306, 370, 12
CENTRE, INNER = CARD / 2, CARD - 2 * PAD
CARD_TEXT_LEFT = PAD + 13
CARD_TITLE_LEFT = CARD_TEXT_LEFT + 55
POINT = 72 / 254
DEFAULT_DPI = 600
WHITE, INK, FRAME = "#FFFFFF", "#22384C", "#354F65"
SLATE, RULE, LIGHT = "#546E80", "#C1D2DB", "#EFF5F8"
CORAL, BLUE, GOLD, PURPLE, TEAL = "#D96953", "#496EB3", "#B58136", "#8773C1", "#218F88"
PEACH, SKY, SAND, LILAC, MINT = "#FCE9E2", "#E6EFF9", "#FFF3DB", "#F1EDF9", "#E2F5F1"
DEEP_TEAL, DEEP_PURPLE = "#116F69", "#6752A0"
FONTS = [family for family in ("Arial", "Helvetica", "Liberation Sans", "DejaVu Sans")
         if family in {font.name for font in fontManager.ttflist}]
STYLE = {
    "font.family": FONTS,
    "font.size": 7.2,
    "svg.fonttype": "none",
    "svg.hashsalt": STEM,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "lines.scale_dashes": False,
    "path.simplify": False,
    "text.parse_math": False,
    "text.hinting": "no_hinting",
    "savefig.facecolor": WHITE,
    "savefig.bbox": None,
}
METRICS = TextToPath()


def panel(figure, name, left, top, width, height):
    axis = figure.add_axes((left / WIDTH, 1 - (top + height) / HEIGHT,
                            width / WIDTH, height / HEIGHT), label=name)
    axis.set(xlim=(0, width), ylim=(height, 0))
    axis.set_axis_off()
    return axis


def box(axis, left, top, width, height, fill, edge="none", radius=11, stroke=1.9):
    options = dict(facecolor=fill, edgecolor=edge, linewidth=stroke * POINT, clip_on=False)
    if radius:
        shape = FancyBboxPatch((left, top), width, height,
                               boxstyle=f"round,pad=0,rounding_size={radius}", **options)
    else:
        shape = Rectangle((left, top), width, height, **options)
    axis.add_patch(shape)


def dot(axis, centre, level, radius, fill, edge="none", stroke=2):
    axis.add_patch(Circle((centre, level), radius, facecolor=fill, edgecolor=edge,
                          linewidth=stroke * POINT, clip_on=False))


def line(axis, points, color, stroke=2, dashed=False):
    axis.plot(*zip(*points), color=color, linewidth=stroke * POINT,
              linestyle=(0, (10 * POINT, 8 * POINT)) if dashed else "-",
              solid_capstyle="round", solid_joinstyle="round", clip_on=False, zorder=1)


def curve(axis, points, color, stroke=3):
    path = VectorPath(points, [VectorPath.MOVETO] + [VectorPath.CURVE4] * (len(points) - 1))
    axis.add_patch(PathPatch(path, facecolor="none", edgecolor=color, linewidth=stroke * POINT,
                             capstyle="round", joinstyle="round", clip_on=False))


def polygon(axis, points, fill, edge="none", stroke=2):
    axis.add_patch(Polygon(points, closed=True, facecolor=fill, edgecolor=edge,
                           linewidth=stroke * POINT, joinstyle="round", clip_on=False))


def arrow(axis, start, end, level, color=FRAME):
    line(axis, [(start, level), (end - 9, level)], color, 3.2)
    polygon(axis, [(end - 11, level - 6.6), (end, level), (end - 11, level + 6.6)], color)


def label(axis, left, baseline, text, size=25.5, bold=False, color=INK,
          align="left", italic=False):
    return axis.text(left, baseline, text, fontsize=size * POINT, color=color,
                     fontweight="bold" if bold else "normal", ha=align, va="baseline",
                     fontstyle="italic" if italic else "normal", clip_on=False)


def middle(axis, centre, baseline, text, size=25.5, bold=False, color=INK):
    return label(axis, centre, baseline, text, size, bold, color, "center")


def notation(axis, centre, baseline, expression, size=25.5):
    runs = []
    for token in re.split(r"(\*[^*]+\*|_[^_]+_)", expression):
        if not token:
            continue
        italic, subscript = token.startswith("*"), token.startswith("_")
        text = token[1:-1] if italic or subscript else token
        fontsize = size * .75 if subscript else size
        props = FontProperties(family=FONTS, size=fontsize, style="italic" if italic else "normal")
        advance = METRICS.get_text_width_height_descent(text, props, False)[0]
        runs.append((text, fontsize, italic, size * .22 if subscript else 0, advance))
    left = centre - sum(run[-1] for run in runs) / 2
    for text, fontsize, italic, shift, advance in runs:
        label(axis, left, baseline + shift, text, fontsize, italic=italic)
        left += advance


def badge(axis, centre, level, text, color, radius=20, size=26):
    dot(axis, centre, level, radius, color)
    middle(axis, centre, level + size * .35, text, size, True, WHITE).set_zorder(4)


def hypotheses(axis):
    box(axis, PAD, 12, INNER, 194, LIGHT, SLATE)
    middle(axis, CENTRE, 49, "Li | PEO–LiTFSI", 29, True)
    for left, width, color in ((23, 41, "#607B8D"), (64, 51, "#F2B19D"), (115, 37, "#D1F0EC")):
        box(axis, left, 66, width, 57, color, SLATE, 0, 1.5)
    middle(axis, 43.5, 102, "Li", 21, True, WHITE)
    middle(axis, 89.5, 102, "SEI", 20, True)
    curve(axis, [(120, 102), (128, 80), (138, 117), (147, 88)], TEAL, 3.8)
    dot(axis, 128, 80, 4.5, BLUE)
    dot(axis, 140, 111, 4.5, CORAL)
    middle(axis, 221, 87, "MIEU [31]", 23, True, FRAME)
    middle(axis, 221, 117, "EO:Li 20:1", 23, True)
    middle(axis, CENTRE, 157, "First plating · 60 °C", 25.5, True)
    notation(axis, CENTRE, 190, "Process · *P* · *j* · cycle", 24.5)
    middle(axis, CENTRE, 246, "Predicted signatures", 27, True)
    cards = (
        ("H1", CORAL, PEACH, ("Continuous", "reduction"),
         ("Products build up", "*R*_int_ rises over time")),
        ("H2", GOLD, SAND, ("Stress-induced", "contact loss"),
         ("Contact area falls", "*R*_int_ varies with *P*")),
        ("H3", TEAL, MINT, ("Current", "localization"),
         ("Ion gradients form", "Li plates unevenly")),
    )
    for index, (code, color, fill, heading, predictions) in enumerate(cards):
        top = 262 + 182 * index
        box(axis, PAD, top, INNER, 172, fill, color)
        badge(axis, 48, top + 43, code, color, 25, 24.5)
        for offset, title in zip((37, 68), heading):
            label(axis, 90, top + offset, title, 26.5, True)
        line(axis, [(29, top + 86), (277, top + 86)], color, 1.25)
        middle(axis, CENTRE, top + 121, predictions[0], 26.5)
        notation(axis, CENTRE, top + 154, predictions[1], 26)


FACTORS = (
    ("P", CORAL, PEACH, "Polymer", ("Coordination sites", "Backbone · mol. wt.", "Crystallinity")),
    ("S", BLUE, SKY, "Salt", ("Anion · EO:Li ratio", "Concentration", "Ion association")),
    ("A", GOLD, SAND, "Additive", ("Interphase former", "Scavenger · stabilizer", "Reactive precursor")),
    ("X", PURPLE, LILAC, "Crosslinking", ("Density · topology", "Modulus · swelling", "Segmental motion")),
    ("M", TEAL, MINT, "Li surface", ("Coating · native layer", "Roughness · energy", "Pretreatment")),
)


def variables(axis):
    for index, (code, color, fill, title, lines) in enumerate(FACTORS):
        top = 12 + index * 159.2
        box(axis, PAD, top, INNER, 149.2, fill, color)
        badge(axis, CARD_TEXT_LEFT + 21, top + 34, code, color, 21, 27)
        label(axis, CARD_TITLE_LEFT, top + 44, title, 30, True)
        for offset, text in zip((79, 108, 137), lines):
            label(axis, CARD_TEXT_LEFT, top + offset, text, 25.5)


def model_icon(axis, level, model, color):
    dot(axis, CARD_TEXT_LEFT + 22, level, 22, color)
    if model == "ML":
        nodes = [(34, level + 9), (42, level - 3), (52, level + 3), (60, level - 10)]
        line(axis, nodes, WHITE, 3.3)
        for centre, height in nodes:
            dot(axis, centre, height, 3.5, WHITE)
    elif model == "MD":
        nodes = [(36, level - 7), (56, level - 11), (59, level + 9), (36, level + 12)]
        line(axis, nodes + nodes[:1], WHITE, 2.8)
        for (centre, height), fill in zip(nodes, (WHITE, "#FFD088", WHITE, "#FFB6A4")):
            dot(axis, centre, height, 5.3, fill)
    else:
        line(axis, [(31, level + 9), (38, level - 7), (47, level + 2), (56, level - 13),
                    (63, level + 9), (31, level + 9)], WHITE, 3.1)


def screening(axis):
    tools = (
        (12, 225, "ML", "ML ranking", SKY, BLUE,
         ("Generate candidates", "Calibrated uncertainty", "Pareto: performance,", "cost and risk"),
         "Retrain on mismatch"),
        (247, 188, "MD", "MD descriptors", MINT, TEAL,
         ("Solvation · coordination", "Transport · mobility", "Interfacial structure"),
         "Within model limits"),
        (445, 188, "DFT", "DFT reactivity", LILAC, PURPLE,
         ("Reduction · adsorption", "Pathways · energetics", "Candidate products"),
         "Flag reactive leads"),
    )
    for top, height, model, title, fill, color, lines, note in tools:
        box(axis, PAD, top, INNER, height, fill, color)
        model_icon(axis, top + 35, model, color)
        label(axis, CARD_TITLE_LEFT, top + 45, title, 27.5, True)
        for index, text in enumerate(lines):
            size = 24 if text.startswith("Solvation") else 25.5
            label(axis, CARD_TEXT_LEFT, top + 85 + 30 * index, text, size)
        box(axis, 22, top + height - 37, 262, 29, WHITE, radius=6)
        middle(axis, CENTRE, top + height - 15, note, 23.5, True)
    box(axis, PAD, 643, INNER, 155, WHITE, SLATE)
    middle(axis, CENTRE, 678, "Exclusion gates", 29, True)
    for top, color, fill, text in ((691, TEAL, MINT, "Transport"),
                                    (726, CORAL, PEACH, "Reactivity"),
                                    (761, GOLD, SAND, "Processability")):
        box(axis, 23, top, 260, 30, fill, radius=6)
        dot(axis, 43, top + 15, 6.8, color)
        label(axis, 61, top + 24, text, 25.5)


def matrix_symbol(axis, centre, level, kind, color=SLATE):
    if kind == "control":
        dot(axis, centre, level, 9, WHITE, SLATE, 2.8)
    elif kind == "varied":
        box(axis, centre - 14, level - 14, 28, 28, color, radius=5)
        middle(axis, centre, level + 7.6, "Δ", 22, True, WHITE)
    else:
        dot(axis, centre, level, 8, "#9AAEBA")


def readout_icon(axis, centre, level, title, color):
    if title == "EIS":
        line(axis, [(centre - 24, level + 12), (centre - 24, level - 12),
                    (centre + 24, level - 12)], color, 2.7)
        curve(axis, [(centre - 18, level + 7), (centre - 6, level + 3), (centre, level + 16),
                     (centre + 8, level + 1), (centre + 14, level - 7),
                     (centre + 18, level + 1), (centre + 23, level - 7)], color, 3.6)
    elif title == "Li cycling":
        line(axis, [(centre - 24, level + 12), (centre + 24, level + 12)], color, 3)
        for position, peak in ((centre - 13, level - 6), (centre + 13, level - 13)):
            line(axis, [(position, level + 12), (position, peak)], color, 3)
            line(axis, [(position - 5, peak + 6), (position, peak),
                        (position + 5, peak + 6)], color, 3)
    elif title == "Spectroscopy":
        curve(axis, [(centre - 28, level + 10), (centre - 9, level + 10), (centre - 11, level - 13),
                     (centre - 6, level - 13), (centre - 1, level - 13), (centre + 2, level + 9),
                     (centre + 11, level + 5), (centre + 17, level - 1), (centre + 18, level + 10),
                     (centre + 28, level + 10)], color, 3.6)
    else:
        dot(axis, centre - 11, level - 6, 7.6, color)
        dot(axis, centre + 15, level + 6, 6.4, "#BEB1E4")
        curve(axis, [(centre - 24, level + 13), (centre - 11, level - 3),
                     (centre + 9, level + 12), (centre + 24, level - 13)], SLATE, 3.4)


def controls(axis):
    centre = MATRIX / 2
    middle(axis, centre, 40, "Vary one factor at a time", 26, True)
    table_width, first_col, row_height = MATRIX - 2 * PAD, 101, 40
    step = (table_width - first_col) / len(FACTORS)
    columns = [PAD + first_col + step * (index + .5) for index in range(len(FACTORS))]
    top, bottom = 57, 57 + 8 * row_height
    box(axis, PAD, top, table_width, 8 * row_height, WHITE, SLATE, 10, 2.2)
    box(axis, PAD + 1, top + 1, table_width - 2, row_height - 1, LIGHT, radius=9)
    for index in range(5):
        position = PAD + first_col + step * index
        line(axis, [(position, top), (position, bottom)], "#A5B7C2", 1.6)
    for index in range(1, 8):
        level = top + index * row_height
        line(axis, [(PAD, level), (MATRIX - PAD, level)], SLATE if index in (1, 3) else RULE, 1.7)
    middle(axis, PAD + first_col / 2, top + 30, "Sample", 23.5, True)
    for position, (code, color, *_) in zip(columns, FACTORS):
        middle(axis, position, top + 31, code, 28, True, color)
    names = ["B0", "C0"] + ["Δ" + factor[0] for factor in FACTORS]
    for row, name in enumerate(names):
        level = top + (row + 1.5) * row_height
        middle(axis, PAD + first_col / 2, level + 9.5, name, 26.5, True)
        for col, position in enumerate(columns):
            kind = "control" if row == 1 else "varied" if col == row - 2 else "fixed"
            matrix_symbol(axis, position, level, kind, FACTORS[col][1])
    for position, kind, text in ((25, "fixed", "Fixed"), (128, "control", "Control"),
                                 (257, "varied", "Varied")):
        matrix_symbol(axis, position, 405, kind)
        label(axis, position + (22 if kind == "varied" else 16), 414, text, 24)
    middle(axis, centre, 454, "Orthogonal readouts", 29, True)
    readouts = (
        ("EIS", SKY, BLUE, "*R*_int_(*t*)", "Kinetics"),
        ("Li cycling", MINT, TEAL, "Stability", "Polarization"),
        ("Spectroscopy", PEACH, CORAL, "Chemistry", "Time · depth"),
        ("Imaging", LILAC, PURPLE, "Contact", "Morphology"),
    )
    for index, (title, fill, color, first, second) in enumerate(readouts):
        left = PAD + 178 * (index % 2)
        top = 468 + 142 * (index // 2)
        box(axis, left, top, 168, 132, fill, color)
        readout_icon(axis, left + 84, top + 21, title, color)
        middle(axis, left + 84, top + 60, title, 23 if title == "Spectroscopy" else 26, True)
        notation(axis, left + 84, top + 89, first, 24.5)
        middle(axis, left + 84, top + 120, second, 24.5)
    box(axis, PAD, 755, table_width, 43, "#FAEBCF", radius=8)
    middle(axis, centre, 785, "Predefine the signature", 26, True)


def decisions(axis):
    middle(axis, CENTRE, 40, "Predicted signature", 27.5, True)
    polygon(axis, [(CENTRE, 51), (294, 128), (CENTRE, 205), (12, 128)], LIGHT, SLATE, 2.3)
    middle(axis, CENTRE, 119, "Matched by", 25.5, True)
    middle(axis, CENTRE, 149, "≥2 readouts?", 26.5, True, DEEP_TEAL)
    line(axis, [(CENTRE, 209), (CENTRE, 216)], FRAME, 3)
    polygon(axis, [(146, 214), (160, 214), (CENTRE, 225)], FRAME)
    outcomes = (
        (231, 155, TEAL, MINT, "Advance",
         ("Mechanism and", "performance agree in", "matched replicates")),
        (397, 155, PURPLE, LILAC, "Resolve",
         ("Readouts disagree:", "choose a test that", "separates H1–H3")),
        (563, 155, GOLD, SAND, "Reject & retain",
         ("Gate fails or data", "refute a hypothesis:", "log negative results")),
    )
    for top, height, color, fill, title, lines in outcomes:
        box(axis, PAD, top, INNER, height, fill, color)
        level = top + 33
        if title == "Resolve":
            badge(axis, 46, level, "?", color, 20, 28)
        else:
            dot(axis, 46, level, 20, color)
            if title == "Advance":
                line(axis, [(36, level), (43, level + 7), (56, level - 8)], WHITE, 4.5)
            else:
                for direction in (-1, 1):
                    line(axis, [(38, level - 8 * direction), (54, level + 8 * direction)], WHITE, 4)
        label(axis, 77, level + 10, title, 28.5 if title == "Reject & retain" else 30, True)
        for offset, text in zip((79, 109, 139), lines):
            label(axis, 28, top + offset, text, 25.5)
    box(axis, PAD, 730, INNER, 68, PEACH, radius=9)
    middle(axis, CENTRE, 757, "Performance ≠", 26, True)
    middle(axis, CENTRE, 786, "mechanistic proof", 26, True)


STAGES = (
    ("a", "Hypotheses", SLATE, CARD, hypotheses),
    ("b", "Design variables", CORAL, CARD, variables),
    ("c", "Screening", TEAL, CARD, screening),
    ("d", "Control matrix", GOLD, MATRIX, controls),
    ("e", "Decision rules", PURPLE, CARD, decisions),
)


def feedback(axis):
    panel_bottom = TOP + PANEL_HEIGHT
    level = (panel_bottom + FOOTER_TOP) / 2
    half_width, half_height = 405, 28
    left, right = WIDTH / 2 - half_width, WIDTH / 2 + half_width
    target = MARGIN + CENTRE
    tip = panel_bottom + 3
    start = WIDTH - MARGIN - CARD
    entry = TOP + 474
    turn = start - GAP / 2
    line(axis, [(start, entry), (turn, entry), (turn, level), (right, level)],
         PURPLE, 3, True)
    line(axis, [(left, level), (target, level), (target, tip + 8)], PURPLE, 3, True)
    polygon(axis, [(target, tip), (target - 7, tip + 12), (target + 7, tip + 12)], PURPLE)
    box(axis, left, level - half_height, right - left, 2 * half_height, WHITE, PURPLE, 12, 2.2)
    middle(axis, WIDTH / 2, level + 10.5, "Discordance → next discriminating experiment", 32, True, DEEP_PURPLE)


def orchestration(axis):
    top = FOOTER_TOP
    box(axis, MARGIN, top, WIDTH - 2 * MARGIN, FOOTER_HEIGHT, "#F6F9FB", FRAME, 17, 3)
    middle(axis, 155, top + 51, "LLM", 34, True)
    middle(axis, 155, top + 84, "orchestration", 29, True)
    steps = (
        (286, 235, SKY, "Retrieve", "Matched MIEUs"),
        (563, 212, PEACH, "Track", "H1–H3"),
        (817, 228, MINT, "Dispatch", "ML · MD · DFT"),
        (1087, 274, SAND, "Coordinate", "Controls & readouts"),
        (1403, 335, LILAC, "Update with sources", "Success · null · failure"),
    )
    for index, (left, width, fill, title, content) in enumerate(steps):
        box(axis, left, top + 12, width, 85, fill, radius=11)
        middle(axis, left + width / 2, top + 47, title, 29, True)
        middle(axis, left + width / 2, top + 81, content, 26)
        if index:
            arrow(axis, left - 36, left - 6, top + 54)
    line(axis, [(42, top + 107), (WIDTH - 42, top + 107)], RULE, 1.8)
    middle(axis, WIDTH / 2, top + 137,
           "Models rank   •   Experiments arbitrate   •   Experts approve causal and safety-critical decisions",
           34, True)


def build_figure():
    figure = plt.figure(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4))
    base = panel(figure, "workflow", 0, 0, WIDTH, HEIGHT)
    feedback(base)
    orchestration(base)
    left = MARGIN
    for index, (letter, title, color, width, render) in enumerate(STAGES):
        axis = panel(figure, letter, left, TOP, width, PANEL_HEIGHT)
        box(axis, 0, 0, width, PANEL_HEIGHT, WHITE, FRAME, 17, 3.3)
        badge(axis, 21, -42, letter, color, 20.5, 27)
        label(axis, 54, -31, title, 31, True)
        render(axis)
        left += width + GAP
        if index < len(STAGES) - 1:
            arrow(base, left - GAP + 5, left - 5, TOP + PANEL_HEIGHT / 2)
    return figure


def check_layout(figure, report):
    from audit_panel_alignment import require_matplotlib_panel_alignment

    report.parent.mkdir(parents=True, exist_ok=True)
    require_matplotlib_panel_alignment(
        figure, axes=figure.axes[1:], panel_ids=list("abcde"), row_groups=[list("abcde")],
        json_out=report, strict=True, require_panel_labels=True, tolerance_pt=1.5,
        gutter_tolerance_pt=1.5, exemptions=[{
            "panels": ["d"], "checks": ["panel-width"],
            "reason": "The six-column control table and paired readouts use a wider panel.",
        }],
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--outdir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--stem", default=STEM)
    parser.add_argument("--formats", nargs="+", default=["svg", "pdf", "png"], choices=EXTENSIONS)
    parser.add_argument("--dpi", type=int, default=DEFAULT_DPI)
    parser.add_argument("--alignment-report", type=Path)
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args(argv)
    with mpl.rc_context(STYLE):
        figure = build_figure()
        figure.canvas.draw()
        if args.alignment_report:
            check_layout(figure, args.alignment_report)
        args.outdir.mkdir(parents=True, exist_ok=True)
        for extension in args.formats:
            target = args.outdir / (args.stem + EXTENSIONS[extension])
            options = {"dpi": args.dpi}
            if extension == "svg":
                with StringIO() as buffer:
                    metadata = {"Title": TITLE, "Description": DESCRIPTION, "Date": None}
                    figure.savefig(buffer, format="svg", metadata=metadata)
                    svg = re.sub(r"<!DOCTYPE svg[^>]*>\s*", "", buffer.getvalue(), count=1)
                    svg = re.sub(r'<text style="([^"]*?)font-size:\s*([\d.]+)px;\s*',
                                 r'<text font-size="\2" style="\1', svg)
                    target.write_text(svg, encoding="utf-8")
            else:
                if extension == "pdf":
                    options["metadata"] = {"Title": TITLE, "Subject": DESCRIPTION, "CreationDate": None}
                elif extension == "tiff":
                    options["pil_kwargs"] = {"compression": "tiff_lzw"}
                figure.savefig(target, **options)
            print(target.name)
        if args.show:
            plt.show()
        plt.close(figure)


if __name__ == "__main__":
    main()
