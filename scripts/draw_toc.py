"""Graphical abstract. From fragmented evidence to a closed loop through the MIEU and the LLM.

Install: python -m pip install matplotlib pillow
Run python draw_toc.py to export TOC.png, TOC.tif, TOC.svg and TOC.pdf to the folder of the script.
Coordinates are in pixels of the original artwork, with the origin at the top left; text positions are left baselines.
Requires Python 3.8+, Matplotlib 3.6+ and Pillow.
"""

from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as Curve
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D
from PIL import Image, ImageFilter


WIDTH, HEIGHT, DPI = 973, 390, 220
SUPERSAMPLE = 6
PT = 72 / DPI
WHITE = "#ffffff"
NAVY = "#2a4660"
INK = "#1e3448"
LIGHT = "#f7fafc"
TEAL = "#3e9799"
MINT = "#e4f2ef"
GOLD = "#d2932d"
CORAL = "#d76f5d"
VIOLET = "#8067a8"
LILAC = "#f0ecf7"
LINK = "#90a1b0"
SEA_LINK = "#80b3b4"

FONTS = ["Arial", "Liberation Sans", "DejaVu Sans"]
FONT = font_manager.FontProperties(family=["sans-serif"])


class Drawing:
    def __init__(self, raster=False):
        self.raster = raster
        self.figure = Figure(
            figsize=(WIDTH / DPI, HEIGHT / DPI),
            dpi=DPI * (SUPERSAMPLE if raster else 1),
            facecolor=WHITE,
        )
        FigureCanvasAgg(self.figure)
        self.axes = self.figure.add_axes((0, 0, 1, 1))
        self.axes.set(xlim=(0, WIDTH), ylim=(HEIGHT, 0))
        self.axes.set_axis_off()

    def add(self, shape, fill, stroke=None, width=0, dash=None):
        shape.set_facecolor(fill or "none")
        shape.set_edgecolor(stroke or "none")
        shape.set_linewidth(width * PT)
        if dash:
            shape.set_linestyle((0, [length * PT for length in dash]))
        shape.set_snap(False)
        self.axes.add_patch(shape)
        return shape

    def box(self, left, top, right, bottom, radius, fill, stroke=NAVY, width=2):
        size = (right - left, bottom - top)
        if radius:
            shape = FancyBboxPatch(
                (left, top), *size, boxstyle=f"round,pad=0,rounding_size={radius}"
            )
        else:
            shape = Rectangle((left, top), *size)
        return self.add(shape, fill, stroke, width)

    def disk(self, center, radius, fill, stroke=None, width=0):
        return self.add(Circle(center, radius), fill, stroke, width)

    def polygon(self, points, fill, stroke=None, width=0):
        return self.add(Polygon(points, joinstyle="miter"), fill, stroke, width)

    def path(self, color, width, start, *segments, fill=None, dash=None, cap="butt",
             join="round"):
        """每段用两数表示直线终点，六数表示三次贝塞尔的两控制点和终点。"""
        vertices = [start]
        codes = [Curve.MOVETO]
        for segment in segments:
            if len(segment) == 2:
                vertices.append(segment)
                codes.append(Curve.LINETO)
            else:
                vertices.extend((segment[:2], segment[2:4], segment[4:6]))
                codes.extend([Curve.CURVE4] * 3)
        shape = PathPatch(Curve(vertices, codes), capstyle=cap, joinstyle=join)
        return self.add(shape, fill, color, width, dash)

    def label(self, text, left, baseline, size, color=INK, stretch=1.026):
        if self.raster:
            glyphs = TextPath((0, 0), text, size=size, prop=FONT)
            matrix = Affine2D().scale(1, -stretch).translate(left, baseline)
            self.add(PathPatch(matrix.transform_path(glyphs)), color)
        else:
            self.axes.text(
                left, baseline, text, fontsize=size * PT, color=color,
                fontproperties=FONT, ha="left", va="baseline", zorder=1,
            )

    def ion(self, center, radius=8.75, width=1.9):
        across, down = center
        arm = radius * 0.56
        self.disk(center, radius, WHITE, TEAL, width)
        self.path(TEAL, width, (across - arm, down), (across + arm, down))
        self.path(TEAL, width, (across, down - arm), (across, down + arm))


def headings(draw):
    draw.label("Fragmented", 134.75, 26.48, 24.3, stretch=1.04)
    draw.label("evidence", 151.35, 51.9, 24.45)
    if draw.raster:
        draw.label("MIEU", 293.33, 38.72, 24.54)
        draw.label("+", 361.25, 41.55, 24.5)
        draw.label("LLM", 384.5, 38.64, 24.25)
    else:
        draw.label("MIEU + LLM", 293.15, 38.8, 24.5)
    draw.label("Interphase", 492.7, 26.5, 24.4, stretch=1.038)
    draw.label("reasoning", 496.65, 51.9, 24.42)
    draw.label("Closed loop", 683.45, 38.8, 24.45, stretch=1.038)


def fragmented_evidence(draw):
    draw.polygon([(141, 75.1), (184, 75.1), (193.55, 85), (193.55, 142),
                  (141, 142)], "#eef3f7", NAVY, 2)
    draw.path(NAVY, 1.7, (184, 75.1), (184, 85.7), (193.5, 85.7), join="miter")
    for row, end in [(95.5, 180), (106.95, 184), (118.1, 176), (129.8, 182)]:
        draw.path("#486279", 1.85, (150, row), (end, row))

    draw.box(206.6, 68.25, 260, 128.7, 5, MINT)
    draw.box(208.75, 69.65, 258, 86, 1.5, "#9bcdce", None, 0)
    for column in (224.05, 242.75):
        draw.path("#405971", 1.5, (column, 68), (column, 128.8))
    for row in (87.7, 107.9):
        draw.path("#405971", 1.55, (206.5, row), (260, row))

    draw.box(137.55, 166.5, 204, 227, 5, "#fff6e6")
    draw.path(GOLD, 2.5, (149.2, 210.2), (157, 210.2, 157, 198, 162.3, 198),
              (166.2, 198, 166.3, 206.9, 170.9, 206.9),
              (175.9, 206.9, 175.6, 185.3, 180.4, 181.5),
              (185.8, 186.1, 184.2, 203.2, 192.6, 203.2))
    draw.path(NAVY, 1.65, (149, 178), (149, 214.7), (194, 214.7), join="miter")
    draw.box(212, 158.6, 263.6, 227, 5, "#f9eae6")
    for center, radius, fill in [
        ((228.55, 176.95), 7, "#e29a8b"), ((249.65, 181.35), 9.6, "#ebb9ae"),
        ((232.8, 200.9), 10.5, "#dfa69c"), ((253.45, 208.8), 6.15, "#e09181"),
    ]:
        draw.disk(center, radius, fill)
    draw.path(NAVY, 2.85, (220, 219.25), (246.4, 219.25), cap="round")

    draw.box(167.4, 247.05, 239.95, 298, 5, LILAC)
    nodes = [(183, 280.5), (197, 261.2), (227.85, 259.45),
             (214.45, 276.1), (230.95, 288.25), (202.45, 290.05)]
    for first, second in [(0, 1), (0, 5), (1, 2), (1, 3), (2, 3), (3, 4)]:
        draw.path(VIOLET, 2, nodes[first], nodes[second])
    for center in nodes:
        draw.disk(center, 5.15, VIOLET, WHITE, 1.45)

    for start, controls in [
        ((193.6, 111.2), (224, 118.2, 247.9, 143.8, 278.8, 189.4)),
        ((260, 97), (269.9, 121.8, 275.8, 155, 277.6, 189.6)),
        ((204, 197.2), (228, 194.2, 251, 191.3, 279.2, 189.4)),
        ((240, 272.8), (257.6, 250, 270.8, 217, 279.1, 189.5)),
    ]:
        draw.path(LINK, 1.65, start, controls, dash=(5.6, 4.3))
    draw.disk((280.1, 189.25), 6.15, NAVY)
    draw.polygon([(283.7, 179), (304.5, 189.3), (283.7, 199.6)], NAVY)


def mieu_containers(draw):
    draw.path(NAVY, 2, (407.7, 150.4), (407.7, 81.7),
              (407.7, 75.9, 403.7, 71.85, 397.8, 71.85), (315.4, 71.85),
              (309.4, 71.85, 305.5, 75.9, 305.5, 81.7), (305.5, 283.7),
              (305.5, 289.6, 309.5, 293.6, 315.4, 293.6), (397.8, 293.6),
              (403.7, 293.6, 407.7, 289.6, 407.7, 283.7), (407.7, 217.9), fill=LIGHT)
    draw.path(None, 0, (305.5, 110.1), (305.5, 81.6),
              (305.5, 75.8, 309.4, 71.85, 315.3, 71.85), (397.8, 71.85),
              (403.6, 71.85, 407.7, 75.8, 407.7, 81.6), (407.7, 110.1), fill=NAVY)
    draw.path("#213d57", 1.15, (305.45, 110), (407.75, 110))
    draw.label("MIEU", 327.15, 99.2, 23.7, WHITE, 1.032)
    for top, fill, edge in [
        (122.75, MINT, "#97c4bd"), (164.8, "#fff4de", "#dfa948"),
        (206.9, "#f9e7e2", "#df9e8f"), (249.05, LILAC, "#a996c2"),
    ]:
        draw.box(316.95, top, 396.45, top + 33.2, 5.6, fill, edge, 1.7)

    draw.path(TEAL, 2.2, (325.8, 140.8), (337, 130.6), (348.5, 140.3),
              (359.9, 130.6), (371, 140.6), join="miter")
    draw.ion((384.45, 138.55), 7.05, 1.7)
    draw.path(GOLD, 1.95, (333.6, 187.4), (333.6, 174.3),
              (333.6, 168.4, 342.3, 168.4, 342.3, 174.3), (342.3, 187.4),
              (347.8, 191.9, 344.5, 200.1, 338, 200.1),
              (331.1, 200.1, 328.4, 191.9, 333.6, 187.4), fill="#fff4de")
    draw.disk((366.9, 181.45), 9.65, "#fff4de", GOLD, 1.95)
    draw.path(GOLD, 1.95, (366.9, 173.1), (366.9, 181.45), (373.1, 186.5))
    for column, row in [(366.85, 215.6), (345.7, 223.4), (377.15, 231.25)]:
        draw.path(CORAL, 1.85, (325.7, row), (386.9, row))
        draw.disk((column, row), 3.95, CORAL)
    draw.path(VIOLET, 2.4, (327.6, 265.1), (335.1, 272.6), (347.8, 257.15))
    draw.disk((366.85, 265.65), 8.8, LILAC, VIOLET, 1.85)
    draw.path(VIOLET, 2, (366.85, 259.9), (366.85, 267.4))
    draw.disk((366.85, 271.15), 1.35, VIOLET)
    draw.path(VIOLET, 1.8, (377.2, 273.4), (377.2, 263.5), (383.5, 257.65),
              (389.65, 257.65), (389.65, 273.4), (376.4, 273.4), join="miter")
    draw.path(VIOLET, 1.8, (383.5, 257.7), (383.5, 264), (389.65, 264), join="miter")


def language_model(draw):
    center = (419.85, 184.1)
    draw.disk(center, 36.3, WHITE)
    halo = Circle(center, 41.1)
    draw.add(halo, None, SEA_LINK, 2.65, (5.85, 5.65))
    draw.disk(center, 31.9, NAVY)
    draw.polygon([(448, 177.7), (462.8, 184.35), (448, 191.5)], NAVY)
    for start, controls in [
        ((396.7, 139.4), (408.65, 144.5, 416, 155.7, 418.6, 167.1)),
        ((396.4, 223.7), (406.5, 219, 415.4, 209.4, 418.6, 200.9)),
        ((396.4, 266), (413.1, 252.6, 422.1, 233.3, 424.1, 216.3)),
    ]:
        draw.path("#78acad", 2.2, start, controls)
    draw.label("LLM", 397.5, 192.95, 23.25, WHITE, 1.042)
    if draw.raster:
        draw.path("#78acad", 1.9, (395.8, 181.55), (403.5, 181.55))


def interphase(draw):
    frame = draw.box(461.9, 90.7, 639.15, 263.3, 12, WHITE, NAVY, 1.6)
    slab = draw.box(461.9, 90.7, 517.25, 263.3, 0, "#64798a", None, 0)
    slab.set_clip_path(frame)
    liquid = draw.box(561, 90.7, 639.15, 263.3, 0, "#ddf1ee", None, 0)
    liquid.set_clip_path(frame)
    for index in range(8):
        row = 110.35 + 19.27 * index
        for column in (477.05, 498.85):
            draw.disk((column + 10.5 * (index % 2), row), 5.25, "#acbdc7")

    left_wall = [
        (517.05, 91.1), (524.1, 107.4, 515.3, 127, 524.7, 143.5),
        (534.1, 160.2, 519.1, 177, 529.2, 195.7), (538.6, 211.5, 524, 234.2, 533, 263),
    ]
    right_wall = [
        (546.75, 91.1), (555.6, 107.75, 545.5, 129.1, 553.65, 144.5),
        (562.05, 160.1, 546.4, 181.35, 557.5, 201.6),
        (566.6, 218.15, 553, 240.9, 560.6, 263.1),
    ]
    returning = [
        (*current[2:4], *current[:2], *previous[-2:])
        for previous, current in reversed(list(zip(right_wall, right_wall[1:])))
    ]
    draw.path(None, 0, *left_wall, right_wall[-1][-2:], *returning, fill="#f2c8b7")
    for wall in (left_wall, right_wall):
        draw.path(CORAL, 2.5, *wall)
    for center, radius, fill in [
        ((537.4, 111.2), 5.4, CORAL), ((545.35, 133.25), 3.5, GOLD),
        ((533.65, 156.15), 4.45, VIOLET), ((546.9, 176.05), 5.4, CORAL),
        ((538.15, 200.85), 3.55, GOLD), ((550.95, 219.4), 4.25, VIOLET),
        ((542.55, 244.65), 5.35, CORAL),
    ]:
        draw.disk(center, radius, fill)
    draw.path("#c94f42", 3.6, (513.25, 223.6), (523.65, 215.35), (529.45, 225.8),
              (537, 215.35), (543.25, 227.35), (551.45, 216.85), (560.85, 226.5),
              cap="round")
    for start, first, second in [
        ((569, 110.55), (581.1, 96.4, 593.85, 123.05, 605.85, 110.15),
         (617.5, 97.3, 629.05, 119.5, 639.95, 108)),
        ((565.75, 150.7), (577.7, 133.55, 593.8, 161.8, 605.85, 147.55),
         (617.5, 134, 629.05, 156.25, 639.95, 146.2)),
        ((568.05, 195.05), (580.55, 179.6, 593.85, 208, 605.85, 193.95),
         (617.5, 179.1, 629.05, 202.55, 639.95, 192.55)),
        ((565.6, 236.95), (577.55, 219.35, 593.85, 247.45, 606.9, 234.55),
         (619.55, 220.7, 629.55, 241.95, 639.95, 232.05)),
    ]:
        wave = draw.path(TEAL, 3.55, start, first, second)
        wave.set_clip_path(frame)
    draw.ion((587, 126.95))
    draw.ion((613.4, 170.05))
    draw.ion((582.85, 213.9))
    draw.path(TEAL, 2.9, (616.85, 126.95), (599.4, 127.3, 578.15, 133, 569, 139))
    draw.polygon([(556.2, 145.8), (570.95, 127), (579.55, 145.8)], TEAL)
    draw.path(TEAL, 2.85, (604.55, 213.85), (592.5, 212.3, 580.9, 209.4, 568, 203.9))
    draw.polygon([(554.5, 198.85), (577.4, 198.85), (568, 217.55)], TEAL)
    draw.box(461.9, 90.7, 639.15, 263.3, 12, None, "#445d72", 1.35)

    draw.path(TEAL, 2.4, (624, 82.6), (599.2, 63.9, 529.3, 62.55, 490.2, 76.3))
    draw.polygon([(474.55, 84.85), (485.45, 64), (497.95, 81.25)], TEAL)
    draw.path(CORAL, 2.45, (479.45, 280.5), (504, 300.9, 574, 301.1, 609, 281.2))
    draw.box(498, 295.4, 587.5, 298, 0, WHITE, None, 0)
    draw.polygon([(622.55, 271.85), (600.15, 278.5), (614.35, 293.85)], CORAL)
    draw.path(NAVY, 2.8, (639.9, 183.65), (650.4, 183.65))
    draw.polygon([(644.05, 173.4), (665, 183.65), (644.05, 194.05)], NAVY)


def closed_loop(draw):
    for start, end in [
        ((705, 109.55), (729.8, 134.1)), ((748, 102.5), (748, 134.1)),
        ((790.9, 109.8), (766.7, 134.15)),
    ]:
        draw.path(LINK, 1.9, start, end)
    for center, fill, edge in [
        ((690.4, 92), "#e9f2f6", NAVY),
        ((748, 78.75), MINT, TEAL),
        ((805.75, 92), "#fff0e8", CORAL),
    ]:
        draw.disk(center, 23.65, fill, edge, 1.85)
    if draw.raster:
        draw.label("DFT", 668.25, 99.85, 22.8)
    else:
        draw.label("DFT", 670.2, 99.55, 20.8)
    draw.label("MD", 730.45, 86.75, 22.86, stretch=1.014)
    draw.label("EIS", 787.75, 100.05, 22.6, stretch=1.036)

    draw.box(698.1, 134.05, 797.95, 225.1, 11.3, LIGHT, NAVY, 2.25)
    draw.box(731.1, 147.1, 764.9, 158, 0, WHITE, NAVY, 1.95)
    draw.box(720.1, 157.65, 775.95, 205, 7.3, WHITE, NAVY, 2.05)
    draw.box(727.1, 168.15, 769.05, 193.85, 2.85, MINT, TEAL, 1.85)
    draw.path(CORAL, 1.95, (734.5, 185.6), (742.9, 169.45, 753.5, 192, 761.75, 176.3))
    draw.polygon([(737.65, 223.85), (758.45, 223.85), (748, 244.45)], NAVY)

    draw.box(710.45, 244.55, 785.55, 289.15, 7.2, LILAC, VIOLET, 1.95)
    draw.path(TEAL, 2.8, (720.1, 266.75), (727.6, 274.25), (740.65, 257.15))
    draw.path(CORAL, 2.6, (757.1, 258.85), (773.2, 275))
    draw.path(CORAL, 2.6, (773.2, 258.85), (757.1, 275))
    draw.path(NAVY, 2.7, (796.25, 264.6), (825, 244.25, 830.55, 171.3, 817.8, 131))
    draw.polygon([(811.5, 116.65), (831.7, 129.1), (813.8, 140.15)], NAVY)


def feedback_and_legend(draw):
    right_end = (636.4, 306.5) if draw.raster else (646.9, 304.7)
    left_start = (481.25, 309.2) if draw.raster else (475.6, 308.55)
    draw.path(VIOLET, 2.8, (710.45, 279.4), (695.9, 291, 669.6, 301.4, *right_end))
    draw.path(VIOLET, 2.8, left_start, (459.45, 306.8, 435.7, 302.8, 417.9, 295.15))
    draw.polygon([(401.7, 288.9), (426.9, 287.8), (417.7, 308.25)], NAVY)
    draw.label("evidence update", 477.7, 317.5, 22.7, stretch=1.035)
    draw.disk((198.7, 359.1), 7.1, TEAL)
    draw.path(WHITE, 2, (194.6, 358.85), (197.7, 362.2), (203.05, 355.85))
    draw.label("Traceable", 212.1, 367.5, 22.55, stretch=1.048)
    draw.path(None, 0, (381.7, 353.4), (390.4, 349.6), (399.1, 353.4),
              (399.1, 360.6), (399.1, 366.3, 395.9, 370.6, 390.4, 373.45),
              (384.6, 370.5, 381.7, 366.35, 381.7, 360.6), fill=GOLD)
    draw.label("Physically constrained", 409.95, 367.45, 22.63, stretch=1.038)
    draw.disk((650.1, 359.1), 8.75, VIOLET)
    draw.path(WHITE, 1.45, (643.95, 359.1), (647, 355.15, 653.1, 355.15, 656.2, 359.1),
              (653.1, 363.15, 647.05, 363.15, 643.95, 359.1))
    draw.disk((650.1, 359.1), 1.65, WHITE)
    draw.label("Human validated", 666, 367.45, 22.6, stretch=1.038)


def compose(raster=False):
    drawing = Drawing(raster)
    headings(drawing)
    fragmented_evidence(drawing)
    mieu_containers(drawing)
    language_model(drawing)
    interphase(drawing)
    closed_loop(drawing)
    feedback_and_legend(drawing)
    drawing.figure.canvas.draw()
    return drawing.figure


def export(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    settings = {
        "font.family": "sans-serif", "font.sans-serif": FONTS, "svg.fonttype": "none",
        "pdf.fonttype": 42, "lines.scale_dashes": False, "path.snap": False,
        "savefig.bbox": None, "svg.hashsalt": "toc-redraw",
    }
    with mpl.rc_context(settings):
        vector = compose()
        vector.savefig(directory / "TOC.svg", metadata={"Date": None})
        vector.savefig(directory / "TOC.pdf", metadata={"CreationDate": None})
        raster = compose(raster=True)
        image = Image.frombuffer("RGBA", raster.canvas.get_width_height(),
                                 raster.canvas.buffer_rgba(), "raw", "RGBA", 0, 1)
        image = image.filter(ImageFilter.GaussianBlur(0.52 * SUPERSAMPLE))
        image = image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
        image.save(directory / "TOC.png", dpi=(DPI, DPI))
        image.save(directory / "TOC.tif", dpi=(DPI, DPI), compression="tiff_lzw")


if __name__ == "__main__":
    export(Path(__file__).resolve().parent)
