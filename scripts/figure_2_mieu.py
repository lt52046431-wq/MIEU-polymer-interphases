"""Figure 2. Minimum Interfacial Evidence Unit (MIEU).

Run python figure_2_mieu.py to export PDF, SVG and a 600 dpi PNG.
The 178 mm wide artwork uses editable text and vector geometry. Coordinates
are in 0.1 mm, with the origin at the upper left of each panel. The spectrum
and interphase icons are schematic, not measured data or microscopy.

Requires Python 3.9+ and Matplotlib 3.6+. Arial is preferred.
"""

import argparse
import re
from io import StringIO
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as VectorPath


STEM = "figure_2_mieu"
TITLE = "Minimum Interfacial Evidence Unit and provenance of interphase knowledge"
DESCRIPTION = (
    "The PEO–LiTFSI/Li example distinguishes measured negative-ion signals from "
    "tentative degradation assignments. MIEU-PEO/Li-001; Weintraut et al. [31], "
    "DOI 10.1002/admi.202500392. The spectrum and interface are schematic."
)
EXTENSIONS = {"svg": ".svg", "pdf": ".pdf", "png": ".png", "tiff": ".tiff"}
DEFAULT_DPI = 600
WIDTH_MM = 178
WIDTH, HEIGHT = WIDTH_MM * 10, 1120
MARGIN, GUTTER, SINGLE = 29, 44, 310
DOUBLE = WIDTH - 2 * MARGIN - 3 * (GUTTER + SINGLE)
TOP, CONTENT = 88, 872
ROW, PITCH = 136, 147.5
POINT = 72 / 254
INK = "#223746"
FRAME = "#334A5E"
SLATE = "#536D7E"
CORAL = "#D97864"
TEAL = "#278F89"
VIOLET = "#8B79C6"
GOLD = "#BC8842"
LINE = "#96AAB5"
PAPER = "#FFFFFF"
LIGHT = "#EDF3F6"
MINT = "#E4F5F1"
LILAC = "#F1EDFA"
SAND = "#FFF3DB"
AVAILABLE = {font.name for font in fontManager.ttflist}
FONTS = [name for name in ("Arial", "Liberation Sans", "Segoe UI", "DejaVu Sans")
         if name in AVAILABLE]
STYLE = {
    "font.family": FONTS,
    "font.size": 7.6,
    "svg.fonttype": "none",
    "svg.hashsalt": STEM,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "text.parse_math": False,
    "text.hinting": "none",
    "text.hinting_factor": 1,
    "savefig.facecolor": PAPER,
    "figure.facecolor": PAPER,
    "savefig.bbox": None,
}


def box(axis, left, top, width, height, fill, edge=None, radius=10, stroke=1.8):
    style = dict(facecolor=fill, edgecolor=edge or "none", linewidth=stroke * POINT,
                 clip_on=False, joinstyle="round")
    if radius:
        patch = FancyBboxPatch((left, top), width, height,
                               boxstyle=f"round,pad=0,rounding_size={radius}", **style)
    else:
        patch = Rectangle((left, top), width, height, **style)
    axis.add_patch(patch)


def dot(axis, center, level, radius, color):
    axis.add_patch(Circle((center, level), radius, fc=color, ec="none", clip_on=False))


def line(axis, points, color=SLATE, stroke=2.4):
    horizontal, vertical = zip(*points)
    axis.plot(horizontal, vertical, color=color, lw=stroke * POINT, clip_on=False,
              solid_capstyle="round", solid_joinstyle="round", zorder=1)


def curve(axis, points, color, stroke):
    codes = [VectorPath.MOVETO] + [VectorPath.CURVE4] * (len(points) - 1)
    axis.add_patch(PathPatch(VectorPath(points, codes), fc="none", ec=color,
                             lw=stroke * POINT, capstyle="round", joinstyle="round"))


def arrow(axis, start, stop, color=SLATE, stroke=3.4, head=11):
    start_x, start_y = start
    end_x, end_y = stop
    length = ((end_x - start_x) ** 2 + (end_y - start_y) ** 2) ** 0.5
    step_x, step_y = (end_x - start_x) / length, (end_y - start_y) / length
    base_x, base_y = end_x - head * step_x, end_y - head * step_y
    line(axis, [start, (base_x + step_x, base_y + step_y)], color, stroke)
    axis.add_patch(Polygon([stop, (base_x - head * step_y * .60, base_y + head * step_x * .60),
                            (base_x + head * step_y * .60, base_y - head * step_x * .60)],
                           fc=color, ec="none", clip_on=False))


def label(axis, left, baseline, text, size=27, bold=False, color=INK, align="left"):
    return axis.text(left, baseline, text, color=color, fontsize=size * POINT,
                     fontweight="bold" if bold else "normal", ha=align, va="baseline",
                     clip_on=False, zorder=4 if color == PAPER else 3)


def centered(axis, center, baseline, text, size=27, bold=False, color=INK):
    return label(axis, center, baseline, text, size, bold, color, "center")


def heading(axis, letter, title, color, width):
    dot(axis, 20, -44, 20, color)
    centered(axis, 20, -37 if letter in "ac" else -35, letter, 28, True, PAPER)
    label(axis, 53, -34, title, 29, True)
    background = "#F7FAFB" if letter in "ac" else PAPER
    box(axis, 0, 0, width, CONTENT, background, radius=17)


def evidence(axis):
    centered(axis, 155, 39, "Fragmented sources", 26.5, True)
    levels = [61, 218, 375, 532, 689]
    captions = (("Text", "p. 10"), ("Table", "EO:Li"), ("Spectra", "ToF-SIMS"),
                ("Image", "Interphase"))
    for level, (title, detail) in zip(levels, captions):
        box(axis, 15, level, 280, 146, PAPER, "#637D8C", 11, 2.3)
        label(axis, 31, level + 127, title, 26.5, True)
        label(axis, 279, level + 127, detail, 22.5, False, INK, "right")

    level = levels[0]
    box(axis, 32, level + 18, 56, 70, LIGHT, "#8B9BA6", 5, 2)
    for offset, right in ((36, 76), (50, 76), (64, 68)):
        line(axis, [(43, level + offset), (right, level + offset)], "#8B9BA6", 2.3)
    box(axis, 104, level + 15, 138, 28, "#F8DAB2", radius=5)
    box(axis, 104, level + 50, 92, 28, "#D8F0EC", radius=5)
    label(axis, 111, level + 37.5, "PEO 600K", 24.5, True)
    label(axis, 111, level + 72.5, "60 °C", 24.5, True)
    line(axis, [(104, level + 89), (275, level + 89)], LINE, 2.1)

    level = levels[1]
    box(axis, 32, level + 16, 246, 76, "#F6F9FB", radius=0)
    box(axis, 152, level + 54, 126, 38, "#DDE8F4", radius=0)
    box(axis, 32, level + 16, 246, 76, "none", "#8BA1AE", radius=0)
    line(axis, [(32, level + 54), (278, level + 54)], "#8BA1AE", 1.8)
    line(axis, [(152, level + 16), (152, level + 92)], "#8BA1AE", 1.8)
    for center, first, second in ((92, "PEO", "EO:Li"), (215, "LiTFSI", "20:1")):
        centered(axis, center, level + 43, first, 23.5)
        centered(axis, center, level + 82, second, 24.5, second == "20:1")

    level = levels[2]
    line(axis, [(34, level + 21), (34, level + 93), (276, level + 93)], "#8BA4B2", 2)
    peaks = [(40, 85), (56, 83), (65, 78), (75, 47), (83, 28), (89, 82),
             (111, 83), (134, 86), (142, 76), (151, 56), (160, 36), (168, 83),
             (188, 83), (209, 85), (218, 69), (229, 42), (236, 24), (249, 75),
             (271, 81)]
    curve(axis, [(left, level + height) for left, height in peaks], CORAL, 4.2)
    for center, baseline, fragment in ((77, 32, "O⁻"), (154, 41, "F⁻"), (232, 28, "LiS⁻")):
        centered(axis, center, level + baseline, fragment, 23.5, True)

    level = levels[3]
    for left, width, fill in ((32, 62, "#718997"), (94, 56, "#F1B19F"), (150, 128, "#D7F0EC")):
        box(axis, left, level + 18, width, 73, fill, "#607686", radius=0, stroke=2.1)
    centered(axis, 63, level + 63, "Li", 25, True, PAPER)
    centered(axis, 122, level + 63, "SEI", 22.5, True)
    centered(axis, 214, level + 50, "PEO", 23.5)
    chain = [(160, 77), (181, 57), (196, 90), (217, 69), (238, 48), (248, 68), (269, 54)]
    curve(axis, [(left, level + height) for left, height in chain], TEAL, 4.4)
    for center, height, color in ((168, 42, "#446DAA"), (199, 67, CORAL), (257, 40, "#446DAA")):
        dot(axis, center, level + height, 6.5, color)

    level = levels[4]
    box(axis, 15, level, 280, 168, "#F7EBCF", GOLD, 11, 2.3)
    line(axis, [(39, level + 28), (39, level + 139)], GOLD, 2.5)
    for index, text in enumerate(("Source anchors", "DOI · page", "Span · cell · panel", "Datum · version")):
        baseline = level + 37 + 37 * index
        dot(axis, 39, baseline - 9, 5, GOLD)
        label(axis, 56, baseline, text, 25 if not index else 23.5, index == 0)


FIELDS = (
    ("Composition", "PEO 600K + LiTFSI", "EO:Li = 20:1"),
    ("Counter material", "Li metal", "Deposited in situ"),
    ("Processing", "Ar · 75 °C overnight", "Hot press at 90 °C"),
    ("Operation", "60 °C · Li plating", "Electron flood gun"),
    ("Interphase state", "First plating", "Early SEI formation"),
    ("Characterization", "ToF-SIMS (−)", "Time-resolved"),
    ("Observation", "O⁻, F⁻, LiS⁻ ↑", "Signals rise rapidly"),
    ("Interpretation", "Possible PEO or", "TFSI⁻ degradation"),
    ("Uncertainty", "Fragment assignment", "Beam effects · trace H₂O"),
    ("Provenance", "Weintraut et al. [31]", "10.1002/admi.202500392"),
)


def record(axis):
    box(axis, 0, 0, DOUBLE, 66, "#FBE4DD", radius=17)
    box(axis, 0, 49, DOUBLE, 17, "#FBE4DD", radius=0)
    box(axis, 116, 14, 128, 38, CORAL, radius=19)
    centered(axis, 180, 41.5, "Example", 23, False, PAPER)
    label(axis, 268, 45, "MIEU-PEO/Li-001", 34, True)
    context = ("#71899D", "#DFE9F4", "#F4F8FA", "#D9E3EA")
    measured = (TEAL, "#D8F0EC", "#F0F9F7", "#C6E6E0")
    inferred = (VIOLET, "#E7DFF5", "#F5F2FA", "#DED5F0")
    source = (GOLD, "#F7EBCF", "#FFF9ED", "#F3E6C9")
    families = [context] * 5 + [measured] * 2 + [inferred] * 2 + [source]
    for number, (title, first, second) in enumerate(FIELDS, start=1):
        left = 15 if number <= 5 else 335
        level = 81 + (number - 1) % 5 * PITCH
        accent, badge, shade, edge = families[number - 1]
        outlined = number in (2, 4, 7, 9)
        box(axis, left, level, SINGLE, ROW, PAPER if outlined else shade,
            edge if outlined else None, radius=10, stroke=1.65)
        box(axis, left, level, 8, ROW, accent, radius=4)
        axis.add_patch(Circle((left + 32, level + 31), 17.3, fc=badge, ec=accent, lw=1.9 * POINT))
        marker = centered(axis, left + 32, level + 38.5, str(number), 21.5 if number < 10 else 20)
        marker.set_zorder(4)
        label(axis, left + 61, level + 41, title, 28.5, True)
        first_size = {4: 27, 5: 28, 6: 28, 7: 33, 9: 24, 10: 24}.get(number, 25)
        second_size = {1: 28, 8: 25, 9: 22.8, 10: 22.4}.get(number, 24)
        label(axis, left + 20, level + 81, first, first_size, number in (4, 5, 6, 7),
              "#086A65" if number == 7 else INK)
        label(axis, left + 20, level + 115, second, second_size, number == 1)
    box(axis, 15, 817, 630, 44, LIGHT, radius=8)
    centered(axis, 208, 848.5, "Observation ≠ interpretation", 26.5, True)
    line(axis, [(401, 826), (401, 852)], LINE, 1.8)
    centered(axis, 523, 848.5, "NR = not reported", 26.5)


def knowledge(axis):
    center = SINGLE / 2
    box(axis, 13, 16, 284, 217, "#EAF6F4", TEAL, 12, 2.8)
    dot(axis, 45, 48, 18.5, TEAL)
    line(axis, [(36, 45), (54, 45)], PAPER, 3.2)
    line(axis, [(45, 36), (45, 58)], PAPER, 3.2)
    line(axis, [(36, 57), (54, 57)], PAPER, 3.2)
    label(axis, 74, 58, "Ontology", 27.5, True)
    for index, (raw, normalized) in enumerate((("PEO 600K", "Polymer"), ("LiTFSI", "Li salt"),
                                               ("60 °C", "333 K"))):
        baseline = 113 + 47 * index
        box(axis, 22, baseline - 29, 266, 40, PAPER, radius=7)
        label(axis, (29, 53, 59)[index], baseline, raw, 26, index == 2)
        arrow(axis, (159, baseline - 9), (178, baseline - 9), SLATE, 2.4, 9)
        label(axis, 185, baseline, normalized, 26, index == 2)
    arrow(axis, (center, 240), (center, 262), FRAME, 3.8, 12)

    box(axis, 13, 269, 284, 301, "#F4F8FA", "#607686", 12, 2.8)
    centered(axis, center, 308, "Knowledge graph", 27.5, True)
    for start, stop in (((88, 370), (136, 388)), ((222, 370), (174, 388)),
                        ((136, 432), (87, 450)), ((174, 432), (223, 450)),
                        ((87, 494), (133, 512)), ((223, 494), (177, 512))):
        line(axis, [start, stop], "#8398A5", 2.5)
    for center_x, center_y, width, text, fill, edge, color in (
        (88, 348, 102, "20:1", "#DFE9F4", "#71899D", INK),
        (222, 348, 102, "60 °C", "#F9DEBB", CORAL, INK),
        (155, 410, 190, "First plating", "#E9E2F7", VIOLET, INK),
        (87, 472, 128, "ToF-SIMS", "#D8F0EC", TEAL, INK),
        (223, 472, 128, "Signals ↑", "#D8F0EC", TEAL, INK),
        (155, 534, 204, "Source anchor", "#F7EBCF", GOLD, INK),
    ):
        box(axis, center_x - width / 2, center_y - 22, width, 44, fill, edge, radius=11, stroke=2)
        highlight = text == "First plating"
        centered(axis, center_x, center_y + 9, text, 27.5 if highlight else 26, highlight, color)
    arrow(axis, (center, 577), (center, 599), FRAME, 3.8, 12)
    box(axis, 13, 606, 284, 250, LILAC, VIOLET, 12, 2.8)
    dot(axis, 45, 638, 18.5, VIOLET)
    centered(axis, 45, 648, "?", 29, True, PAPER)
    label(axis, 74, 648, "RAG · LLM", 27.5, True)
    centered(axis, center, 684, "Match composition,", 23.5)
    centered(axis, center, 713, "state and conditions", 23.5)
    arrow(axis, (center, 725), (center, 744), VIOLET, 3.5, 11)
    centered(axis, center, 772, "Retrieve MIEUs", 25.5, True)
    centered(axis, center, 800, "with source anchors", 22.5)
    box(axis, 25, 811, 260, 33, PAPER, "#A397C2", 8, 1.6)
    centered(axis, center, 835, "Claim ↔ field ↔ source", 22)


def decision(axis, level, height, title, fill, edge, accent, symbol):
    box(axis, 14, level, 282, height, fill, edge, 12, 2.8)
    dot(axis, 45, level + 32, 18, accent)
    if symbol == "tick":
        line(axis, [(36, level + 32), (42, level + 39), (54, level + 25)], PAPER, 4.2)
    elif symbol == "unequal":
        centered(axis, 45, level + 41, "≠", 29, True, PAPER)
    else:
        line(axis, [(38, level + 32), (52, level + 32)], PAPER, 5)
    label(axis, 73, level + 41, title, 24.5, True)


def outputs(axis):
    center = SINGLE / 2
    box(axis, 14, 16, 282, 183, LIGHT, "#607686", 12, 2.8)
    centered(axis, center, 57, "What forms during", 26, True)
    centered(axis, center, 89, "first plating?", 26, True)
    centered(axis, center, 132, "PEO–LiTFSI/Li", 26)
    box(axis, 28, 146, 254, 36, PAPER, radius=7)
    centered(axis, center, 172, "EO:Li = 20:1 · 60 °C", 23.5, True)
    arrow(axis, (center, 206), (center, 228), FRAME, 3.8, 12)

    decision(axis, 235, 184, "Matched evidence", MINT, TEAL, TEAL, "tick")
    label(axis, 30, 308, "Same composition,", 23.5)
    label(axis, 30, 337, "state and method", 23.5)
    label(axis, 30, 368, "Candidate products only", 22.5)
    label(axis, 30, 401, "Fields 7–8 · Ref. 31", 23.5, True)

    decision(axis, 436, 181, "Conflicts retained", SAND, GOLD, GOLD, "unequal")
    label(axis, 30, 516, "Rank by comparability,", 21)
    label(axis, 30, 548, "directness & source quality", 21)
    label(axis, 30, 591, "No silent averaging", 23.5, True)

    decision(axis, 634, 222, "Abstain", LILAC, VIOLET, VIOLET, "minus")
    label(axis, 30, 708, "Missing ratio, pressure,", 22.8)
    label(axis, 30, 738, "state or source support", 22.8)
    line(axis, [(30, 757), (279, 757)], "#CFC4E5", 1.6)
    for baseline, text in ((794, "Seek evidence"), (834, "Test alternatives")):
        arrow(axis, (33, baseline - 8), (58, baseline - 8), VIOLET, 3.3, 11)
        label(axis, 70, baseline, text, 23.5, True)


def provenance(axis):
    for center in (184, 713, 1242, 1596):
        for level in (969, 981):
            line(axis, [(center, level), (center, level + 5)], GOLD, 2.4)
    arrow(axis, (40, 1000), (1740, 1000), GOLD, 3.4, 14)
    stages = ("Source ID", "Span · cell · panel", "MIEU field", "KG edge",
              "Retrieved record", "Answer sentence")
    for index, text in enumerate(stages):
        center = 190 + 280 * index
        axis.add_patch(Circle((center, 1000), 9, fc=PAPER, ec=GOLD, lw=3 * POINT))
        centered(axis, center, 1048, text, 30)
    centered(axis, WIDTH / 2, 1099, "Provenance backbone", 34, True)


def panel(figure, name, left, top, width, height):
    axis = figure.add_axes([left / WIDTH, 1 - (top + height) / HEIGHT,
                            width / WIDTH, height / HEIGHT], label=name)
    axis.set(xlim=(0, width), ylim=(height, 0))
    axis.set_axis_off()
    return axis


def build_figure():
    figure = plt.figure(figsize=(WIDTH_MM / 25.4, HEIGHT / 254), dpi=300)
    base = panel(figure, "provenance", 0, 0, WIDTH, HEIGHT)
    provenance(base)
    left = MARGIN
    for letter, title, width, color, draw in (
        ("a", "Raw evidence", SINGLE, SLATE, evidence),
        ("b", "MIEU record", DOUBLE, CORAL, record),
        ("c", "Knowledge layer", SINGLE, TEAL, knowledge),
        ("d", "Bounded outputs", SINGLE, VIOLET, outputs),
    ):
        axis = panel(figure, letter, left, TOP, width, CONTENT)
        heading(axis, letter, title, color, width)
        draw(axis)
        box(axis, 0, 0, width, CONTENT, "none", FRAME, radius=17, stroke=3.6)
        left += width + GUTTER
        if letter != "d":
            midpoint = TOP + CONTENT / 2
            arrow(base, (left - GUTTER + 7, midpoint), (left - 6, midpoint), FRAME, 4.4, 13)
    return figure


def check_layout(figure, report):
    from audit_panel_alignment import require_matplotlib_panel_alignment

    report.parent.mkdir(parents=True, exist_ok=True)
    require_matplotlib_panel_alignment(
        figure, axes=figure.axes[1:], panel_ids=list("abcd"),
        row_groups=[list("abcd")], json_out=report, strict=True,
        require_panel_labels=True, tolerance_pt=1.5, gutter_tolerance_pt=1.5,
        exemptions=[{"panels": ["b"], "checks": ["panel-width"],
                     "reason": "The two-column record contains the ten MIEU fields and their shared header."}],
    )


def main():
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--outdir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--stem", default=STEM)
    parser.add_argument("--formats", nargs="+", default=["svg", "pdf", "png"], choices=EXTENSIONS)
    parser.add_argument("--dpi", type=int, default=DEFAULT_DPI)
    parser.add_argument("--alignment-report", type=Path, help="Optional audit_panel_alignment JSON")
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()
    with mpl.rc_context(STYLE):
        figure = build_figure()
        figure.canvas.draw()
        if args.alignment_report:
            check_layout(figure, args.alignment_report)
        args.outdir.mkdir(parents=True, exist_ok=True)
        for extension in args.formats:
            target = args.outdir / (args.stem + EXTENSIONS[extension])
            if extension == "svg":
                with StringIO() as vector:
                    metadata = {"Title": TITLE, "Description": DESCRIPTION, "Date": None}
                    figure.savefig(vector, format="svg", metadata=metadata)
                    svg = re.sub(r"<!DOCTYPE svg[^>]*>\s*", "", vector.getvalue(), count=1)
                    svg = re.sub(r'<text style="([^"]*?)font-size:\s*([\d.]+)px;\s*',
                                 r'<text font-size="\2" style="\1', svg)
                    target.write_text(svg, encoding="utf-8")
            else:
                options = {"dpi": args.dpi}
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
