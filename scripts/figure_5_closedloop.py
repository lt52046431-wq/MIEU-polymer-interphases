"""Figure 5. Constrained closed-loop discovery for polymer-electrolyte interphases.

Run python figure_5_closedloop.py for an editable SVG, PDF and 600 dpi PNG.
Use --formats svg pdf png tiff --dpi 600 --outdir out for alternate exports.
All coordinates are tenths of a millimetre from the top left of each panel.
The workflow is proposed; the readout icons are conceptual, not measurements.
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


STEM = "figure_5_closedloop"
TITLE = "Constrained closed-loop discovery for polymer-electrolyte interphases"
DESCRIPTION = (
    "Proposed evidence cycle with two human gates, external safety interlocks, "
    "multimodal readouts, outcome triage and versioned MIEU and knowledge graph updates. "
    "The LLM coordinates the workflow. Tools calculate, experiments arbitrate and "
    "experts approve causal and safety-critical decisions. The three-stage roadmap "
    "combines separately demonstrated capabilities."
)
EXTENSIONS = {"svg": ".svg", "pdf": ".pdf", "png": ".png", "tiff": ".tiff"}
DEFAULT_DPI = 600
WIDTH_MM = 178
HEIGHT_MM = 120
WIDTH, HEIGHT = WIDTH_MM * 10, HEIGHT_MM * 10
POINT = 72 / 254
MARGIN, PANEL_WIDTH = 25, WIDTH - 50
CYCLE_TOP, CYCLE_HEIGHT = 16, 940
ROAD_TOP, ROAD_HEIGHT = 974, 210
INSET, RIGHT = 16, PANEL_WIDTH - 16
CARD, GAP = 312, 34
STARTS = tuple(INSET + index * (CARD + GAP) for index in range(3))
LEFT_END = STARTS[-1] + CARD
LAB = LEFT_END + GAP
LAB_WIDTH = RIGHT - LAB
LAB_CENTRE = (RIGHT + LAB) / 2
MID_LEFT = 84
TRIAGE, BOTTOM = 524, 679
ROW_TOP, ROW_END = 70, 298
WHITE, INK, FRAME = "#FFFFFF", "#22384C", "#354F65"
SLATE, RULE, LIGHT = "#546E80", "#C4D5DF", "#EFF5F8"
CORAL, BLUE, GOLD, PURPLE, TEAL = "#D96953", "#496EB3", "#B58136", "#8773C1", "#218F88"
PEACH, SKY, SAND, LILAC, MINT = "#FCE9E2", "#E6EFF9", "#FFF3DB", "#F1EDF9", "#E2F5F1"
VIOLET, RUST = "#634B9C", "#A43F30"
FONTS = [name for name in ("Arial", "Helvetica", "Liberation Sans", "DejaVu Sans")
         if name in {font.name for font in fontManager.ttflist}]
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


def box(axis, left, top, width, height, fill, edge="none", radius=12, stroke=2, dashed=False):
    options = dict(facecolor=fill, edgecolor=edge, linewidth=stroke * POINT, clip_on=False,
                   linestyle=(0, (11 * POINT, 7 * POINT)) if dashed else "-")
    if radius:
        patch = FancyBboxPatch((left, top), width, height,
                               boxstyle=f"round,pad=0,rounding_size={radius}", **options)
    else:
        patch = Rectangle((left, top), width, height, **options)
    axis.add_patch(patch)


def dot(axis, centre, level, radius, fill, edge="none", stroke=2):
    axis.add_patch(Circle((centre, level), radius, facecolor=fill, edgecolor=edge,
                          linewidth=stroke * POINT, clip_on=False))


def line(axis, points, color=FRAME, stroke=2):
    axis.plot(*zip(*points), linewidth=stroke * POINT, color=color, solid_capstyle="round",
              solid_joinstyle="round", clip_on=False, zorder=1)


def curve(axis, points, color, stroke=3.2):
    path = VectorPath(points, [VectorPath.MOVETO] + [VectorPath.CURVE4] * (len(points) - 1))
    axis.add_patch(PathPatch(path, facecolor="none", edgecolor=color, linewidth=stroke * POINT,
                             capstyle="round", joinstyle="round", clip_on=False))


def arrow(axis, start, end, color=FRAME, head=11, stroke=3.3):
    dx, dy = end[0] - start[0], end[1] - start[1]
    distance = (dx ** 2 + dy ** 2) ** .5
    dx, dy = dx / distance, dy / distance
    base_x, base_y = end[0] - head * dx, end[1] - head * dy
    side_x, side_y = -dy * head * .57, dx * head * .57
    line(axis, [start, (base_x + dx, base_y + dy)], color, stroke)
    triangle = [end, (base_x + side_x, base_y + side_y), (base_x - side_x, base_y - side_y)]
    axis.add_patch(Polygon(triangle, facecolor=color, edgecolor="none", clip_on=False))


def label(axis, left, baseline, text, size=25.5, bold=False, color=INK, align="left", italic=False):
    return axis.text(left, baseline, text, fontsize=size * POINT, color=color, ha=align,
                     va="baseline", fontweight="bold" if bold else "normal",
                     fontstyle="italic" if italic else "normal", clip_on=False)


def middle(axis, centre, baseline, text, size=25.5, bold=False, color=INK):
    return label(axis, centre, baseline, text, size, bold, color, "center")


def notation(axis, anchor, baseline, expression, size=25, align="center"):
    metrics = TextToPath()
    runs = []
    for token in re.split(r"(\*[^*]+\*|_[^_]+_)", expression):
        if not token:
            continue
        italic, subscript = token.startswith("*"), token.startswith("_")
        text = token[1:-1] if italic or subscript else token
        fontsize = size * .76 if subscript else size
        props = FontProperties(family=FONTS, size=fontsize, style="italic" if italic else "normal")
        advance = metrics.get_text_width_height_descent(text, props, False)[0]
        runs.append((text, fontsize, italic, size * .21 if subscript else 0, advance))
    left = anchor - sum(run[-1] for run in runs) / 2 if align == "center" else anchor
    for text, fontsize, italic, shift, advance in runs:
        label(axis, left, baseline + shift, text, fontsize, italic=italic)
        left += advance


def badge(axis, centre, level, text, color, radius=20, size=26):
    dot(axis, centre, level, radius, color)
    middle(axis, centre, level + size * .35, text, size, True, WHITE).set_zorder(4)


def heading(axis, left, top, step, title, color, size=30):
    badge(axis, left + 33, top + 32, step, color)
    label(axis, left + 65, top + 42, title, size, True)


def panel(figure, letter, top, height, title, color):
    axis = figure.add_axes((MARGIN / WIDTH, 1 - (top + height) / HEIGHT,
                            PANEL_WIDTH / WIDTH, height / HEIGHT), label=letter)
    axis.set(xlim=(0, PANEL_WIDTH), ylim=(height, 0))
    axis.set_axis_off()
    box(axis, 0, 0, PANEL_WIDTH, height, WHITE, FRAME, 19, 3.5)
    badge(axis, 36, 32, letter, color, 21, 28)
    label(axis, 72, 43, title, 34, True)
    return axis


def selection(axis):
    cards = (
        ("1", "MIEUs + KG", SLATE, LIGHT, "#DCE8F2",
         ("10 fields · Fig. 2b", "Match conditions", "Trace each source"),
         ("Retain conflicts and", "negative results")),
        ("2", "Hypotheses", CORAL, "#FFF8F5", PEACH,
         ("Interphase growth", "Contact loss / fracture", "Current localization"),
         ("Predict a distinct", "signature for each")),
        ("3", "Active learning", GOLD, "#FFFAEF", "#F9E9C6",
         ("Hypothesis to test", "Materials & conditions", "Readout to use"),
         ("Information gain vs.", "cost and risk")),
    )
    for left, (step, title, color, fill, strip, lines, note) in zip(STARTS, cards):
        box(axis, left, ROW_TOP, CARD, ROW_END - ROW_TOP, fill, color, 14, 2.3)
        heading(axis, left, ROW_TOP, step, title, color, 30.5)
        for index, text in enumerate(lines):
            baseline = ROW_TOP + 82 + 34 * index
            if step == "1":
                middle(axis, left + CARD / 2, baseline, text, 28, index == 0)
            elif step == "2":
                badge(axis, left + 32, baseline - 8, f"H{index + 1}", (CORAL, GOLD, TEAL)[index],
                      15.7, 19.5)
                label(axis, left + 57, baseline, text, 24.5)
            else:
                dot(axis, left + 29, baseline - 8, 13, WHITE, GOLD, 1.8)
                numeral = ("i", "ii", "iii")[index]
                middle(axis, left + 29, baseline - 1, numeral, 20, True, FRAME).set_zorder(4)
                label(axis, left + 59, baseline, text, 24.5)
        box(axis, left + 10, ROW_TOP + 164, CARD - 20, 55, strip, radius=8)
        for offset, text in zip((185, 212), note):
            middle(axis, left + CARD / 2, ROW_TOP + offset, text, 24, True)
    for left in STARTS[1:]:
        arrow(axis, (left - GAP + 4, 184), (left - 4, 184))


def gate(axis, left, top, width, number, first, second):
    box(axis, left, top, width, 74, LILAC, PURPLE, 13, 2.3)
    if number == 1:
        dot(axis, left + 34, top + 37, 19, PURPLE)
        line(axis, [(left + 24, top + 37), (left + 31, top + 44), (left + 44, top + 29)],
             WHITE, 4)
    else:
        badge(axis, left + 34, top + 37, "?", PURPLE, 19, 26)
    label(axis, left + 65, top + 47, f"Human gate {number}", 28.5, True, VIOLET)
    divider = left + 271
    line(axis, [(divider, top + 12), (divider, top + 62)], "#C6B9E5", 2)
    centre = (divider + left + width) / 2
    middle(axis, centre, top + 30, first, 25)
    middle(axis, centre, top + 59, second, 25.5, number == 1)


def orchestrator(axis):
    left, top = MID_LEFT, 415
    width = LEFT_END - left
    box(axis, left, top, width, 237, WHITE, FRAME, 16, 3.6)
    centre, level = left + 38, top + 37
    dot(axis, centre, level, 23, SLATE)
    for offset_x, offset_y in ((0, -13), (-12, 7), (12, 7)):
        node = (centre + offset_x, level + offset_y)
        line(axis, [(centre, level), node], WHITE, 2.7)
        dot(axis, *node, 4.6, WHITE)
    dot(axis, centre, level, 5, "#A4E1DC")
    label(axis, left + 76, top + 48, "LLM orchestrator", 33, True)
    label(axis, LEFT_END - 20, top + 47, "Coordinates tasks and tracks workflow state",
          28, color=SLATE, align="right")
    steps = (
        (190, SKY, "Retrieve", "Matched MIEUs"),
        (116, SAND, "Track", "H1–H3"),
        (149, MINT, "Dispatch", "Typed tools"),
        (137, PEACH, "Parse", "Logs · QC"),
        (165, LILAC, "Update", "MIEUs + KG"),
    )
    gap = (width - 32 - sum(step[0] for step in steps)) / (len(steps) - 1)
    position = left + 16
    for index, (span, fill, title, detail) in enumerate(steps):
        box(axis, position, top + 74, span, 90, fill, radius=10)
        middle(axis, position + span / 2, top + 110, title, 27, True)
        middle(axis, position + span / 2, top + 146, detail, 24)
        if index:
            arrow(axis, (position - gap + 5, top + 119), (position - 5, top + 119))
        position += span + gap
    box(axis, left + 16, top + 178, width - 32, 44, LIGHT, radius=8)
    middle(axis, left + width / 2, top + 209,
           "Audit trail: model · prompt · tool version · inputs · outputs · approval", 27, True)


def tool_icon(axis, centre, level, compute):
    dot(axis, centre, level, 20, BLUE if compute else TEAL)
    if compute:
        points = [(centre - 11, level + 2), (centre + 4, level - 10), (centre + 11, level + 8)]
        line(axis, points + points[:1], WHITE, 2.3)
        for point, color in zip(points, (WHITE, WHITE, "#FFC1AB")):
            dot(axis, *point, 4.9, color)
    else:
        line(axis, [(centre - 8, level - 12), (centre + 8, level - 12)], WHITE, 2.6)
        line(axis, [(centre - 5, level - 12), (centre - 5, level - 3), (centre - 13, level + 12),
                    (centre + 13, level + 12), (centre + 5, level - 3), (centre + 5, level - 12)],
             WHITE, 2.6)
        line(axis, [(centre - 8, level + 5), (centre + 8, level + 5)], WHITE, 2.1)


def execution(axis):
    box(axis, LAB, ROW_TOP, LAB_WIDTH, 303, "#FFFAF8", CORAL, 15, 2.8, True)
    heading(axis, LAB, ROW_TOP, "4", "Compute & test", TEAL)
    label(axis, RIGHT - 13, ROW_TOP + 42, "Safety outside LLM control", 27, True, RUST, "right")
    tool_width = 309
    tools = (
        ("Compute", BLUE, SKY, ("Spectra · circuit fits", "Models · uncertainty", "DFT · MD · networks")),
        ("Experiment", TEAL, MINT, ("Simulate first", "Robotic film prep", "Typed *T* · *P* · *j* protocols")),
    )
    for index, (title, color, fill, lines) in enumerate(tools):
        left = LAB + 15 + 321 * index
        box(axis, left, 133, tool_width, 169, fill, color, 12)
        tool_icon(axis, left + 34, 167, index == 0)
        label(axis, left + 66, 177, title, 29, True)
        centre = left + tool_width / 2
        for offset, text in enumerate(lines):
            baseline = 216 + 34 * offset
            if "*" in text:
                notation(axis, centre, baseline, text, 25)
            else:
                middle(axis, centre, baseline, text, 26)
    box(axis, LAB + 15, 315, LAB_WIDTH - 30, 43, PEACH, radius=8)
    middle(axis, LAB_CENTRE, 344, "Hard interlocks: voltage · T · P · compatibility · motion", 23.5, True, RUST)


def readout_icon(axis, centre, level, name, color):
    if name == "EIS":
        line(axis, [(centre - 26, level + 10), (centre - 26, level - 10), (centre + 26, level - 10)],
             color, 2.7)
        curve(axis, [(centre - 20, level + 6), (centre - 10, level + 1), (centre - 2, level + 15),
                     (centre + 6, level + 2), (centre + 13, level - 7),
                     (centre + 18, level + 2), (centre + 24, level - 5)], color)
    elif name == "Spectra":
        curve(axis, [(centre - 27, level + 9), (centre - 10, level + 9), (centre - 11, level - 11),
                     (centre - 6, level - 11), (centre - 1, level - 11), (centre + 1, level + 9),
                     (centre + 10, level + 4), (centre + 16, level - 5), (centre + 17, level + 9),
                     (centre + 27, level + 9)], color)
    elif name == "Imaging":
        dot(axis, centre - 12, level - 5, 6.8, color)
        dot(axis, centre + 14, level + 5, 5.9, "#B9A7DD")
        curve(axis, [(centre - 25, level + 11), (centre - 10, level - 3),
                     (centre + 9, level + 12), (centre + 24, level - 11)], SLATE)
    else:
        line(axis, [(centre - 24, level + 10), (centre + 24, level + 10)], color, 3)
        for position, peak in ((centre - 12, level - 8), (centre + 11, level - 13)):
            arrow(axis, (position, level + 10), (position, peak), color, 9, 3)


def results(axis):
    box(axis, LAB, 396, LAB_WIDTH, 164, WHITE, SLATE, 14, 2.3)
    heading(axis, LAB, 393, "5", "Multimodal results", BLUE)
    label(axis, RIGHT - 16, 435, "Matched conditions", 30, True, SLATE, "right")
    tiles = (
        ("EIS", "*R*_int_(*t*)", BLUE, SKY),
        ("Spectra", "Chemistry", CORAL, PEACH),
        ("Imaging", "Contact", PURPLE, LILAC),
        ("Cycling", "Stability", TEAL, MINT),
    )
    for index, (title, detail, color, fill) in enumerate(tiles):
        left = LAB + 15 + index * 160
        box(axis, left, 449, 150, 99, fill, radius=9)
        readout_icon(axis, left + 75, 468, title, color)
        middle(axis, left + 75, 509, title, 26, True)
        notation(axis, left + 75, 535, detail, 24.5)


def update(axis):
    width = TRIAGE - GAP - INSET
    centre = INSET + width / 2
    box(axis, INSET, BOTTOM, width, 245, LIGHT, SLATE, 14, 2.3)
    heading(axis, INSET, BOTTOM, "7", "Evidence update", SLATE, 31)
    box(axis, INSET + 14, BOTTOM + 64, width - 28, 43, "#DCE8F2", radius=8)
    middle(axis, centre, BOTTOM + 96, "Each result → new MIEU", 32, True)
    middle(axis, centre, BOTTOM + 140, "Observed outcome ≠ inferred cause", 25, True)
    middle(axis, centre, BOTTOM + 173, "Unverified claims → hypotheses", 25.5)
    middle(axis, centre, BOTTOM + 205, "Raw data · QC · uncertainty · diagnosis", 24.5)
    middle(axis, centre, BOTTOM + 234, "Version MIEUs, KG and decisions", 24.5, True, FRAME)


def triage(axis):
    width = RIGHT - TRIAGE
    box(axis, TRIAGE, BOTTOM, width, 245, WHITE, SLATE, 14, 2.3)
    heading(axis, TRIAGE, BOTTOM + 4, "6", "Outcome triage", GOLD)
    for left, span, fill, text in (
        (TRIAGE + 301, 446, MINT, "Success → replicate & validate"),
        (TRIAGE + 759, 417, SAND, "Null / irreproducible → retain"),
    ):
        box(axis, left, BOTTOM + 15, span, 43, fill, radius=8)
        middle(axis, left + span / 2, BOTTOM + 46, text, 28, True)
    cases = (
        ("Material / scientific", CORAL, PEACH, "×",
         ("QC passes; H fails or", "a short/fracture recurs"), ("Revise model", "Penalize candidate")),
        ("Experimental error", GOLD, SAND, "!",
         ("QC or a control fails,", "or the signal is weak"), ("Censor result", "Repeat or redesign")),
        ("Automation error", PURPLE, LILAC, "↻",
         ("Logs flag dispensing,", "link or parsing faults"), ("Recover system", "No material penalty")),
        ("Cause unassigned", SLATE, LIGHT, "?",
         ("Diagnostic checks", "find no clear cause"), ("Keep as uncertain", "Repeat with controls")),
    )
    span = (width - 28 - 3 * 12) / 4
    for index, (title, color, fill, symbol, signs, actions) in enumerate(cases):
        left = TRIAGE + 14 + index * (span + 12)
        box(axis, left, BOTTOM + 70, span, 162, fill, color, 10)
        badge(axis, left + 26, BOTTOM + 97, symbol, color, 15, 22)
        label(axis, left + 50, BOTTOM + 105, title, 24, True)
        for baseline, text in zip((133, 160), signs):
            middle(axis, left + span / 2, BOTTOM + baseline, text, 25)
        line(axis, [(left + 13, BOTTOM + 171), (left + span - 13, BOTTOM + 171)], color, 1.2)
        for baseline, text in zip((197, 223), actions):
            middle(axis, left + span / 2, BOTTOM + baseline, text, 24.5, True)


def evidence_cycle(axis):
    line(axis, [(346, 17), (346, 51)], RULE, 2.5)
    middle(axis, 1046, 44,
           "Tools calculate  •  Experiments arbitrate  •  Experts approve causal and safety-critical decisions",
           29.5, True)
    selection(axis)
    gate(axis, MID_LEFT, 320, LEFT_END - MID_LEFT, 1,
         "New protocols · anomalies · extrapolation", "Approve · revise · stop")
    orchestrator(axis)
    execution(axis)
    results(axis)
    gate(axis, LAB, 581, LAB_WIDTH, 2,
         "Review peaks, circuit choices,", "causal claims & anomalies")
    triage(axis)
    update(axis)
    active_centre = STARTS[-1] + CARD / 2
    arrow(axis, (active_centre, ROW_END + 3), (active_centre, 318))
    arrow(axis, (LEFT_END + 4, 357), (LAB - 5, 357))
    for start, end in ((376, 393), (563, 579), (658, BOTTOM - 3)):
        arrow(axis, (LAB_CENTRE, start), (LAB_CENTRE, end))
    arrow(axis, (TRIAGE - 4, 801), (TRIAGE - GAP + 4, 801))
    arrow(axis, (49, BOTTOM - 4), (49, ROW_END + 5), PURPLE, 17, 4.5)


def roadmap(axis):
    line(axis, [(413, 34), (1130, 34)], RULE, 2.4)
    label(axis, RIGHT - 5, 45, "Capabilities demonstrated separately", 31, True, SLATE, "right")
    stages = (
        ("Foundation", BLUE, SKY, "MIEUs · ontology · KG · provenance",
         "Keep conflicts and negative results"),
        ("Mechanism-ready", PURPLE, LILAC, "Reconstruct states · version tools",
         "Test H1–H3 at matched conditions"),
        ("Constrained autonomy", TEAL, MINT, "Active learning · gates · interlocks",
         "Device validation · full audit trail"),
    )
    widths = (535, 508, 501)
    gap = (RIGHT - INSET - sum(widths)) / (len(widths) - 1)
    left = INSET
    for index, (title, color, fill, first, second) in enumerate(stages):
        box(axis, left, 64, widths[index], 132, fill, color, 14, 2.3)
        heading(axis, left, 64, str(index + 1), title, color, 34)
        label(axis, left + 19, 146, first, 30.5)
        label(axis, left + 19, 182, second, 30.5)
        if index:
            arrow(axis, (left - gap + 8, 130), (left - 8, 130))
        left += widths[index] + gap


def build_figure():
    figure = plt.figure(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4))
    evidence_cycle(panel(figure, "a", CYCLE_TOP, CYCLE_HEIGHT, "Evidence cycle", SLATE))
    roadmap(panel(figure, "b", ROAD_TOP, ROAD_HEIGHT, "Proposed roadmap", TEAL))
    return figure


def check_layout(figure, report):
    from audit_panel_alignment import require_matplotlib_panel_alignment

    report.parent.mkdir(parents=True, exist_ok=True)
    require_matplotlib_panel_alignment(
        figure, axes=figure.axes, panel_ids=["a", "b"], column_groups=[["a", "b"]],
        require_panel_labels=True, strict=True, json_out=report,
        tolerance_pt=1.5, gutter_tolerance_pt=1.5,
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
