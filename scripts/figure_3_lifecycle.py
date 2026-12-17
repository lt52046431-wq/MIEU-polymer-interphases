"""Figure 3. History-dependent polymer-electrolyte interphase states.

Run python figure_3_lifecycle.py to export PDF, editable SVG and 600 dpi PNG.
Use --formats svg pdf png tiff --dpi 600 --outdir out for an alternate export.
The sketches and traces are conceptual. The four stages indicate sequence;
the discontinuity in the morphology track represents a retained evidence gap.
Dimensions are in tenths of a millimetre, measured from each panel's top left.
Requires Python 3.8+ and Matplotlib 3.6+.
"""

import argparse
import re
from io import StringIO
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.font_manager import fontManager
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as VectorPath


STEM = "figure_3_lifecycle"
TITLE = "History-dependent interphase state"
DESCRIPTION = (
    "Formation, ion transport, dynamic evolution and failure. Each stage links "
    "direct evidence and a bounded LLM task to a model and a discriminating test. "
    "The drawings and curves are conceptual. Open chevrons indicate sequence only. "
    "The three matched states do not represent calibrated time."
)
EXTENSIONS = {"svg": ".svg", "pdf": ".pdf", "png": ".png", "tiff": ".tiff"}
DEFAULT_DPI = 600
WIDTH_MM = 180
WIDTH, HEIGHT = WIDTH_MM * 10, 1160
MARGIN, GUTTER, CARD = 29, 34, 410
TOP, CARD_HEIGHT = 90, 777
CENTRE = CARD / 2
SECTION_HEADING_SIZE = 33
POINT = 72 / 254
WHITE, INK, FRAME = "#FFFFFF", "#22384C", "#385369"
GREY, RULE = "#506778", "#CDD9E2"
BLUE, TEAL, GOLD, CORAL, PURPLE = "#3B7192", "#289E90", "#D79627", "#E26C53", "#7C69B3"
ELECTRODE, POLYMER, INTERPHASE = "#435B70", "#E9F7F5", "#F7DCD6"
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


def panel(figure, name, left, top, width, height):
    axis = figure.add_axes((left / WIDTH, 1 - (top + height) / HEIGHT,
                            width / WIDTH, height / HEIGHT), label=name)
    axis.set(xlim=(0, width), ylim=(height, 0))
    axis.set_axis_off()
    return axis


def box(axis, left, top, width, height, fill, edge="none", radius=0, stroke=2):
    style = dict(facecolor=fill, edgecolor=edge, linewidth=stroke * POINT, clip_on=False)
    if radius:
        shape = FancyBboxPatch((left, top), width, height,
                               boxstyle=f"round,pad=0,rounding_size={radius}", **style)
    else:
        shape = Rectangle((left, top), width, height, **style)
    axis.add_patch(shape)
    return shape


def line(axis, points, color, stroke=2, dashed=False):
    coordinates = list(zip(*points))
    axis.plot(*coordinates, color=color, linewidth=stroke * POINT,
              linestyle=(0, (9 * POINT, 7 * POINT)) if dashed else "-",
              solid_capstyle="round", solid_joinstyle="round", clip_on=False, zorder=1)


def curve(axis, points, color, stroke=4, dashed=False, fill="none"):
    path = VectorPath(points, [VectorPath.MOVETO] + [VectorPath.CURVE4] * (len(points) - 1))
    axis.add_patch(PathPatch(path, facecolor=fill, edgecolor=color, linewidth=stroke * POINT,
                             linestyle=(0, (8 * POINT, 7 * POINT)) if dashed else "-",
                             capstyle="round", joinstyle="round", clip_on=False))


def dot(axis, left, top, radius, fill, edge="none", stroke=2):
    axis.add_patch(Circle((left, top), radius, facecolor=fill, edgecolor=edge,
                          linewidth=stroke * POINT, clip_on=False))


def triangle(axis, points, color):
    axis.add_patch(Polygon(points, closed=True, facecolor=color, edgecolor="none"))


def label(axis, left, baseline, text, size=26, bold=False, color=INK, align="left", italic=False):
    return axis.text(left, baseline, text, fontsize=size * POINT, color=color,
                     fontweight="bold" if bold else "normal", ha=align, va="baseline",
                     fontstyle="italic" if italic else "normal", clip_on=False)


def middle(axis, center, baseline, text, size=26, bold=False, color=INK):
    return label(axis, center, baseline, text, size, bold, color, "center")


def open_arrow(axis, left, right, level, head=15):
    line(axis, [(left, level), (right, level)], GREY, 3)
    line(axis, [(right - head, level - head * .58), (right, level),
                (right - head, level + head * .58)], GREY, 3.8)


def lithium(axis, center, level):
    dot(axis, center, level, 16.8, WHITE, GOLD, 2.7)
    middle(axis, center, level + 6.8, "Li⁺", 19.5, True)


def key(axis, items):
    for left, color, text in items:
        dot(axis, left, 282, 4.5, color)
        label(axis, left + 7.5, 291, text, 25.5, color=FRAME)


def formation(axis):
    box(axis, 42, 125, 86, 127, ELECTRODE, radius=10)
    for center, level in ((65, 149), (99, 179), (65, 206), (99, 230)):
        dot(axis, center, level, 8, "#AEC2D1")
    curve(axis, [(128, 125), (141, 138), (133, 154), (146, 166),
                 (133, 182), (144, 200), (132, 214), (144, 229), (134, 240), (128, 252),
                 (143, 252), (162, 252), (177, 252), (168, 237), (179, 222), (166, 206),
                 (179, 190), (168, 174), (179, 157), (167, 142), (178, 134), (177, 125),
                 (162, 125), (143, 125), (128, 125)], CORAL, 2.6, fill="#F4CBC2")
    for center, level, color in ((152, 151, GOLD), (157, 190, PURPLE), (148, 230, CORAL)):
        dot(axis, center, level, 7.2, color)
    box(axis, 177, 125, 191, 127, POLYMER, TEAL, 10)
    curve(axis, [(197, 149), (224, 124), (249, 170), (280, 146),
                 (305, 125), (329, 166), (352, 145)], TEAL, 5)
    curve(axis, [(197, 204), (220, 179), (250, 230), (280, 200),
                 (308, 174), (332, 214), (353, 192)], TEAL, 5)
    lithium(axis, 224, 172)
    lithium(axis, 316, 223)
    curve(axis, [(273, 115), (251, 100), (218, 101), (195, 111)], GOLD, 3, True)
    triangle(axis, [(178, 120), (198, 100), (206, 116)], GOLD)
    key(axis, [(11.5, ELECTRODE, "Electrode"), (138, CORAL, "Interphase"), (277, TEAL, "Electrolyte")])


def transport(axis):
    box(axis, 42, 125, 84, 127, ELECTRODE, radius=10)
    box(axis, 126, 125, 51, 127, INTERPHASE, CORAL)
    clip = box(axis, 177, 125, 191, 127, POLYMER, radius=10)
    colors = [to_rgb(value) for value in ("#F5D3C9", "#F9EDD7", "#E7F6F3")]
    for index in range(80):
        segment = index // 40
        share = index % 40 / 39
        shade = tuple(first + (last - first) * share
                      for first, last in zip(colors[segment], colors[segment + 1]))
        band = box(axis, 177 + index * 191 / 80, 125, 191 / 80 + .25, 127, shade)
        band.set_clip_path(clip)
        band.set_clip_on(True)
    box(axis, 177, 125, 191, 127, "none", TEAL, 10)
    curve(axis, [(201, 147), (230, 124), (249, 170), (281, 146),
                 (307, 125), (332, 165), (353, 144)], TEAL, 5)
    curve(axis, [(207, 204), (229, 181), (260, 225), (289, 198),
                 (313, 176), (336, 214), (354, 191)], TEAL, 5)
    for center, level in ((324, 170), (249, 231), (198, 177), (150, 222)):
        lithium(axis, center, level)
    curve(axis, [(342, 108), (293, 98), (228, 98), (172, 113)], TEAL, 4)
    triangle(axis, [(151, 119), (174, 102), (180, 122)], TEAL)
    curve(axis, [(151, 251), (201, 267), (258, 266), (301, 248)], TEAL, 4)
    triangle(axis, [(323, 239), (303, 259), (295, 239)], TEAL)
    key(axis, [(18, ELECTRODE, "Electrode"), (152, CORAL, "Exchange"), (291, TEAL, "Gradient")])


def evolution(axis):
    states = (193, 279, 365)
    for baseline, text in ((137, "Chemistry"), (191, "Polymer phase"), (246, "Morphology")):
        label(axis, 18, baseline, text, 22.5, color=GREY)
    line(axis, [(186, 134), (383, 134)], RULE, 3)
    curve(axis, [(193, 134), (225, 134), (246, 128), (279, 121),
                 (313, 114), (342, 112), (365, 108)], CORAL, 4.6)
    line(axis, [(186, 181), (383, 181)], RULE, 3)
    line(axis, [(193, 181), (229, 181), (248, 160), (307, 160),
                (326, 191), (365, 191)], TEAL, 4.6)
    for center, chemical, phase in zip(states, (134, 121, 108), (181, 160, 191)):
        dot(axis, center, chemical, 6.5, CORAL)
        dot(axis, center, phase, 6.5, TEAL)
    line(axis, [(164, 238), (312, 238)], "#879AA9", 3.8)
    line(axis, [(337, 238), (392, 238)], "#879AA9", 3.8)
    box(axis, 176, 220, 34, 36, "#AEC2D1", radius=7)
    for points, fill, edge in (
        ([(251, 256), (251, 222), (265, 234), (279, 211), (291, 232),
          (307, 218), (307, 256)], "#F3D6A2", GOLD),
        ([(342, 256), (342, 219), (357, 234), (366, 203), (376, 232),
          (389, 210), (389, 256)], "#F4BEB3", CORAL),
    ):
        axis.add_patch(Polygon(points, closed=True, facecolor=fill, edgecolor=edge,
                               linewidth=2 * POINT, joinstyle="miter"))
    for index, center in enumerate(states):
        label(axis, center - 9, 286, "t", 28, color=GREY, italic=True)
        label(axis, center, 292, str(index), 19.5, color=GREY)


def failure(axis):
    box(axis, 42, 125, 84, 127, ELECTRODE, radius=10)
    box(axis, 126, 125, 45, 127, INTERPHASE, CORAL)
    box(axis, 171, 125, 197, 127, POLYMER, TEAL, 10)
    line(axis, [(125, 242), (142, 216), (152, 232), (168, 177), (185, 209),
                (199, 144), (214, 190), (226, 159), (239, 210)], CORAL, 7)
    line(axis, [(269, 129), (282, 158), (264, 184), (289, 210), (272, 248)], GOLD, 4.2)
    for center, level, width, height in ((311, 159, 48, 26), (335, 225, 36, 22)):
        axis.add_patch(Ellipse((center, level), width, height, facecolor=WHITE,
                               edgecolor=PURPLE, linewidth=3 * POINT))
    key(axis, [(35, CORAL, "Dendrites"), (187, GOLD, "Cracks"), (309, PURPLE, "Voids")])


STAGES = (
    ("a", "Formation", BLUE, "#306988", "Passivation or further reaction?", formation,
     ("ATR-FTIR · XPS · SIMS", "Time-resolved kinetics"),
     ("Align precursor, product & time", "Retain competing assignments"),
     "DFT · simulated spectra",
     ("Isotope, contamination &", "component-omission controls")),
    ("b", "Ion transport", TEAL, "#107B70", "Bulk vs. interfacial transport", transport,
     ("EIS · PFG-NMR · Raman", "Diffusion · transference · MD"),
     ("Distinguish scales, methods", "and reference frames"),
     "Circuit · continuum · MD",
     ("Vary temperature, current,", "pressure & surface chemistry")),
    ("c", "Dynamic evolution", GOLD, "#A7650D", "Three clocks at matched states", evolution,
     ("Tomography · DNP-NMR", "Operando spectra · CTTA"),
     ("Map state transitions", "Retain evidence gaps"),
     "Change points · spectral unmixing",
     ("Pair operando & post-mortem", "data at matched states")),
    ("d", "Failure", CORAL, "#BD4C39", "Propagation of instability", failure,
     ("Concentration maps · 3D imaging", "Voltage · EIS · morphology"),
     ("Separate cause, signal & outcome", "Retain alternative explanations"),
     "Transport · phase-field · mechanics",
     ("Synchronize maps, images,", "spectra & cell response")),
)


def stage(axis, letter, title, color, accent, subtitle, sketch, evidence, task, model, test):
    box(axis, 0, 0, CARD, CARD_HEIGHT, WHITE, FRAME, 21, 2.9)
    line(axis, [(19, 2), (CARD - 19, 2)], color, 9)
    dot(axis, 37, 44, 19.5, color)
    middle(axis, 37, 53, letter, 27, True, WHITE)
    label(axis, 73, 55, title, 33, True)
    middle(axis, CENTRE, 88, subtitle, 25, color=GREY)
    sketch(axis)
    for level in (307, 431, 555):
        line(axis, [(20, level), (CARD - 20, level)], RULE, 2)
    for baseline, heading, heading_color, content in (
        (345, "Direct evidence", accent, evidence),
        (469, "Bounded LLM task", "#70569C", task),
    ):
        label(axis, 21, baseline, heading, SECTION_HEADING_SIZE, True, heading_color)
        for offset, text in zip((35, 68), content):
            label(axis, 21, baseline + offset, text, 24 if len(text) > 30 else 25.5)
    label(axis, 21, 593, "Model → test", SECTION_HEADING_SIZE, True, "#A7650D")
    label(axis, 21, 628, model, 23.5 if len(model) > 30 else 25.5)
    box(axis, 13, 649, CARD - 26, 107, "#EAF6F3", radius=13)
    line(axis, [(24, 701), (34, 712), (53, 690)], "#168776", 4.8)
    for baseline, text in zip((695, 728), test):
        label(axis, 63, baseline, text, 24.5)


def history(axis):
    middle(axis, WIDTH / 2, 42, TITLE, 34.5, True)
    open_arrow(axis, 45, WIDTH - 44, 65, 19)
    for index, stage_data in enumerate(STAGES):
        left = MARGIN + index * (CARD + GUTTER)
        dot(axis, left + CENTRE, 65, 7.6, stage_data[2])
        if index:
            center = left - GUTTER / 2
            line(axis, [(center - 5.5, TOP + 36), (center + 6, TOP + 44),
                        (center - 5.5, TOP + 52)], GREY, 3.1)


def ladder(axis):
    middle(axis, WIDTH / 2, 910, "Evidence ladder", 34.5, True)
    for left, right in ((MARGIN, 742), (1058, WIDTH - MARGIN)):
        line(axis, [(left, 898), (right, 898)], RULE, 2.2)
    steps = (
        (358, "Direct observation", BLUE, "#E7EFF4", 30),
        (466, "Constrained interpretation", TEAL, "#E4F4F0", 18),
        (326, "Quantitative test", GOLD, "#FCF2E1", 28),
        (454, "Experimental arbitration", PURPLE, "#F0EDF7", 39),
    )
    gap = (WIDTH - 2 * MARGIN - sum(step[0] for step in steps)) / (len(steps) - 1)
    left = MARGIN
    for index, (width, text, edge, fill, icon_width) in enumerate(steps):
        box(axis, left, 926.5, width, 72, fill, edge, 16, 2.8)
        if index:
            open_arrow(axis, left - gap + 8, left - 8, 962.5, 14)
        icon = left + 16 + icon_width / 2
        if index == 0:
            dot(axis, icon, 962.5, 15, edge)
            dot(axis, icon, 962.5, 5.8, WHITE)
        elif index == 1:
            line(axis, [(icon - 6, 949), (icon + 8, 962.5), (icon - 6, 976)], edge, 5)
        elif index == 2:
            line(axis, [(icon, 948), (icon, 977)], edge, 4)
            for level in (957, 968):
                line(axis, [(icon - 12, level), (icon + 12, level)], edge, 4)
        else:
            line(axis, [(icon - 16, 962), (icon - 4, 975), (icon + 18, 949)], edge, 5)
        middle(axis, left + (width + icon_width + 15) / 2, 974, text, 32, True)
        left += width + gap


def context(axis):
    label(axis, MARGIN, 1050.5, "Evidence links", 33, True)
    for index, (left, text) in enumerate(((350, "Supported or validated"),
                                          (865, "Hypothesis or unresolved link"),
                                          (1476, "Evidence gap"))):
        if index == 2:
            line(axis, [(left, 1039), (left + 28, 1039)], GREY, 4)
            line(axis, [(left + 56, 1039), (left + 84, 1039)], GREY, 4)
        else:
            line(axis, [(left, 1039), (left + 84, 1039)], GREY, 4, dashed=index == 1)
        label(axis, left + 101, 1050.5, text, 32)
    box(axis, MARGIN, 1077, WIDTH - 2 * MARGIN, 66, INK, radius=15)
    middle(axis, 219, 1122, "Observation context", 34, True, WHITE)
    line(axis, [(409, 1091), (409, 1129)], "#93AABB", 2)
    for center, text in ((508, "Material"), (775.5, "Counter-material"), (1070, "Processing"),
                         (1353, "Operating state"), (1641, "Provenance")):
        middle(axis, center, 1122, text, 33, True, WHITE)
    for center in (607, 944, 1195, 1511):
        dot(axis, center, 1110, 4.2, "#F3CC84")


def build_figure():
    figure = plt.figure(figsize=(WIDTH_MM / 25.4, HEIGHT / 254), dpi=300, facecolor=WHITE)
    base = panel(figure, "overview", 0, 0, WIDTH, HEIGHT)
    history(base)
    ladder(base)
    context(base)
    for index, stage_data in enumerate(STAGES):
        left = MARGIN + index * (CARD + GUTTER)
        axis = panel(figure, stage_data[0], left, TOP, CARD, CARD_HEIGHT)
        stage(axis, *stage_data)
    return figure


def check_layout(figure, report):
    from audit_panel_alignment import require_matplotlib_panel_alignment

    report.parent.mkdir(parents=True, exist_ok=True)
    require_matplotlib_panel_alignment(
        figure, axes=figure.axes[1:], panel_ids=list("abcd"), row_groups=[list("abcd")],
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
