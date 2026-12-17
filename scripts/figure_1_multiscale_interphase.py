#!/usr/bin/env python3
"""Source-grounded LLM orchestration for polymer–electrolyte interphase knowledge

Pure-code matplotlib version of the vector figure: every shape, colour, line
style and text position is written out below; no image or SVG file is read.
Canvas: 1780 x 1080 design units = 178 x 108 mm (1 unit = 0.1 mm).

Run
    python figure_1_multiscale_interphase.py                      # -> figure_1_multiscale_interphase.svg / .pdf / .png (600 dpi)
    python figure_1_multiscale_interphase.py --formats svg pdf png tiff --dpi 600 --outdir out
Requires Python 3.8+, matplotlib >= 3.6 and numpy.  Text uses Arial
(falls back to Helvetica / Liberation Sans / DejaVu Sans).
"""
import argparse
from pathlib import Path as FilePath

# =============================================================================
# Drawing engine: vector-graphics primitives on a matplotlib Axes.
#
# Coordinates are design units: origin at the top-left corner, y pointing down,
# 1 unit = 0.1 mm.  Every primitive is painted in call order (painter's model):
# fill first, then stroke, then arrowhead markers.  Line widths, dash lengths and
# font sizes are given in design units and converted to points here.
# =============================================================================
import math
from contextlib import contextmanager
from functools import lru_cache

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import ft2font
from matplotlib.colors import to_rgba
from matplotlib.font_manager import FontProperties, findfont, get_font
from matplotlib.patheffects import withStroke
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from matplotlib.transforms import Affine2D

UNIT_MM = 0.1                       # one design unit = 0.1 mm
PT = 72.0 / 25.4 * UNIT_MM          # points per design unit (= 0.2835 pt)
FONT_STACK = ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"]
SCRIPT_SCALE = 0.65                 # sub-/superscript size relative to the text
SUB_SHIFT, SUP_SHIFT = 0.30, 0.55   # baseline shifts in units of the script size
KAPPA = 0.5522847498307936          # cubic-Bezier handle length for a quarter circle
MITER_LIMIT = 4.0                   # default stroke-miterlimit of the original artwork

RC_PARAMS = {
    "font.family": FONT_STACK,
    "svg.fonttype": "none",         # SVG: real, editable <text>
    "pdf.fonttype": 42,             # PDF: embedded TrueType, editable text
    "ps.fonttype": 42,
    "lines.scale_dashes": False,    # dash lengths are absolute (points)
    "path.simplify": False,         # keep every vertex
    "text.parse_math": False,       # '$' is a literal character
    "axes.unicode_minus": False,
    "text.hinting": "no_hinting",   # unhinted glyph advances = the font's design metrics
    "text.hinting_factor": 1,
}


def _rgba(color, alpha=1.0):
    r, g, b, a = to_rgba(color)
    return (r, g, b, a * alpha)


class Pen:
    """Path builder with absolute commands M, L, H, V, C, S, Q, T and Z.

    Pen(x, y) starts at (x, y); every method returns the pen, so calls chain:
    Pen(0, 0).H(10).V(5).Z()
    """

    def __init__(self, x=None, y=None):
        self.verts, self.codes, self.segs, self.subpaths = [], [], [], []
        self._start = self._cur = self._c2 = self._q = None
        if x is not None:
            self.M(x, y)

    def _put(self, code, *pts):
        for p in pts:
            self.verts.append((float(p[0]), float(p[1])))
            self.codes.append(code)

    def _seg(self, seg):
        self.segs.append(seg)
        self.subpaths[-1]["segs"].append(seg)

    def M(self, x, y):
        self._put(Path.MOVETO, (x, y))
        self.subpaths.append({"segs": [], "closed": False})
        self._start = self._cur = (x, y)
        self._c2 = self._q = None
        return self

    def L(self, x, y):
        self._put(Path.LINETO, (x, y))
        self._seg(("L", self._cur, (x, y)))
        self._cur, self._c2, self._q = (x, y), None, None
        return self

    def H(self, x):
        return self.L(x, self._cur[1])

    def V(self, y):
        return self.L(self._cur[0], y)

    def C(self, x1, y1, x2, y2, x, y):
        self._put(Path.CURVE4, (x1, y1), (x2, y2), (x, y))
        self._seg(("C", self._cur, (x1, y1), (x2, y2), (x, y)))
        self._cur, self._c2, self._q = (x, y), (x2, y2), None
        return self

    def S(self, x2, y2, x, y):
        """Smooth cubic: first handle mirrors the previous second handle."""
        cx, cy = self._cur
        x1, y1 = (2 * cx - self._c2[0], 2 * cy - self._c2[1]) if self._c2 else (cx, cy)
        return self.C(x1, y1, x2, y2, x, y)

    def Q(self, x1, y1, x, y):
        self._put(Path.CURVE3, (x1, y1), (x, y))
        self._seg(("Q", self._cur, (x1, y1), (x, y)))
        self._cur, self._q, self._c2 = (x, y), (x1, y1), None
        return self

    def T(self, x, y):
        """Smooth quadratic: handle mirrors the previous one."""
        cx, cy = self._cur
        x1, y1 = (2 * cx - self._q[0], 2 * cy - self._q[1]) if self._q else (cx, cy)
        return self.Q(x1, y1, x, y)

    def Z(self):
        self._put(Path.CLOSEPOLY, self._start)
        self._seg(("Z", self._cur, self._start))
        self.subpaths[-1]["closed"] = True
        self._cur, self._c2, self._q = self._start, None, None
        return self

    def path(self, dx=0.0, dy=0.0):
        """matplotlib Path, translated by (dx, dy)."""
        return Path(np.asarray(self.verts) + (dx, dy), self.codes)

    def open_arrow(self, length=11, half_width=8):
        tip_x, tip_y = self._cur
        dx, dy = self._tangent(True)
        base_x, base_y = tip_x - length * dx, tip_y - length * dy
        return (self.M(base_x - half_width * dy, base_y + half_width * dx)
                .L(tip_x, tip_y)
                .L(base_x + half_width * dy, base_y - half_width * dx))

    def _tangent(self, at_end):
        """Unit direction at the end (or start) of the path, for markers."""
        segs = self.segs if at_end else self.segs[::-1]
        for seg in reversed(segs):
            start, end = _seg_dirs(seg)
            if (end if at_end else start) is not None:
                return end if at_end else start
        return 1.0, 0.0


def rect_pen(x, y, w, h, rx=0.0, ry=None):
    """Rectangle outline (optionally rounded), starting at (x + rx, y), clockwise."""
    ry = rx if ry is None else ry
    rx, ry = min(rx, w / 2), min(ry, h / 2)
    if rx <= 0 or ry <= 0:
        return Pen(x, y).H(x + w).V(y + h).H(x).Z()
    kx, ky = rx * KAPPA, ry * KAPPA
    r, b = x + w, y + h
    return (Pen(x + rx, y).H(r - rx).C(r - rx + kx, y, r, y + ry - ky, r, y + ry)
            .V(b - ry).C(r, b - ry + ky, r - rx + kx, b, r - rx, b)
            .H(x + rx).C(x + rx - kx, b, x, b - ry + ky, x, b - ry)
            .V(y + ry).C(x, y + ry - ky, x + rx - kx, y, x + rx, y).Z())


def ellipse_pen(cx, cy, rx, ry):
    """Ellipse outline starting at 3 o'clock, clockwise on screen."""
    kx, ky = rx * KAPPA, ry * KAPPA
    return (Pen(cx + rx, cy).C(cx + rx, cy + ky, cx + kx, cy + ry, cx, cy + ry)
            .C(cx - kx, cy + ry, cx - rx, cy + ky, cx - rx, cy)
            .C(cx - rx, cy - ky, cx - kx, cy - ry, cx, cy - ry)
            .C(cx + kx, cy - ry, cx + rx, cy - ky, cx + rx, cy).Z())


class Marker:
    """Arrowhead placed at a path end and turned along the path direction.

    `shape` is drawn in marker units with `ref` landing on the path end point.
    units="strokeWidth" scales the shape by the line width; "userSpaceOnUse" does not.
    """

    def __init__(self, shape, fill, ref, units="strokeWidth"):
        self.shape, self.fill, self.ref, self.units = shape, fill, ref, units

    def paint(self, cv, pen, sw, at_end, alpha):
        ux, uy = pen._tangent(at_end)
        x, y = pen._cur if at_end else pen.verts[0]
        scale = sw if self.units == "strokeWidth" else 1.0
        tf = (Affine2D().translate(-self.ref[0], -self.ref[1]).scale(scale)
              .rotate(math.atan2(uy, ux)).translate(x + cv._dx, y + cv._dy))
        patch = PathPatch(tf.transform_path(self.shape.path()), facecolor=_rgba(self.fill, alpha),
                          edgecolor="none", linewidth=0.0, snap=False)
        cv._add(patch)


class Pattern:
    """Tiled paint: `tile(cv)` draws one width x height tile at the origin."""

    def __init__(self, width, height, tile, x=0.0, y=0.0):
        self.width, self.height, self.tile, self.x, self.y = width, height, tile, x, y

    def paint(self, cv, pen, alpha):
        x0, y0, x1, y1 = pen.path().get_extents().extents
        i0, i1 = math.floor((x0 - self.x) / self.width), math.ceil((x1 - self.x) / self.width)
        j0, j1 = math.floor((y0 - self.y) / self.height), math.ceil((y1 - self.y) / self.height)
        with cv._clipped(pen, alpha):
            for i in range(i0, i1 + 1):
                for j in range(j0, j1 + 1):
                    with cv.group(translate=(self.x + i * self.width, self.y + j * self.height)):
                        self.tile(cv)


class LinearGradient:
    """Linear gradient in object-bounding-box units; stops = [(offset, color, opacity)]."""

    def __init__(self, x1, y1, x2, y2, stops):
        self.x1, self.y1, self.x2, self.y2, self.stops = x1, y1, x2, y2, stops

    def colors(self, t):
        offs = np.array([s[0] for s in self.stops])
        rgba = np.array([_rgba(s[1], s[2]) for s in self.stops])
        t = np.clip(t, 0.0, 1.0)
        return np.stack([np.interp(t, offs, rgba[:, k]) for k in range(4)], axis=-1)

    def paint(self, cv, pen, alpha, px_per_unit=4):
        path = pen.path(cv._dx, cv._dy)
        x0, y0, x1, y1 = path.get_extents().extents
        nx = max(2, int(round((x1 - x0) * px_per_unit)))
        ny = max(2, int(round((y1 - y0) * px_per_unit)))
        u = (np.arange(nx) + 0.5) / nx
        v = (np.arange(ny) + 0.5) / ny
        uu, vv = np.meshgrid(u, v)
        dx, dy = self.x2 - self.x1, self.y2 - self.y1
        t = ((uu - self.x1) * dx + (vv - self.y1) * dy) / (dx * dx + dy * dy)
        img = self.colors(t)
        img[..., 3] *= alpha
        im = cv.ax.imshow(img, extent=(x0, x1, y1, y0), origin="upper", interpolation="bilinear",
                          aspect="auto", resample=True)
        cv._z += 1
        im.set_zorder(cv._z)
        im.set_clip_path(PathPatch(path, transform=cv.ax.transData))


class Canvas:
    """Paints primitives on an Axes in call order, with nested groups."""

    def __init__(self, ax):
        self.ax = ax
        self._dx = self._dy = 0.0
        self._opacity = 1.0
        self._clip = None
        self._z = 0

    # -- groups --------------------------------------------------------------
    @contextmanager
    def group(self, translate=(0.0, 0.0), opacity=1.0, clip=None):
        """Nested group: translation, group opacity and an optional clip outline."""
        saved = (self._dx, self._dy, self._opacity, self._clip)
        self._dx += translate[0]
        self._dy += translate[1]
        self._opacity *= opacity
        if clip is not None:
            if self._clip is not None:
                raise NotImplementedError("nested clip paths")
            self._clip = PathPatch(clip.path(self._dx, self._dy), transform=self.ax.transData)
        try:
            yield self
        finally:
            self._dx, self._dy, self._opacity, self._clip = saved

    @contextmanager
    def _clipped(self, pen, alpha):
        saved = (self._opacity, self._clip)
        if self._clip is not None:
            raise NotImplementedError("pattern fill inside a clipped group")
        self._clip = PathPatch(pen.path(self._dx, self._dy), transform=self.ax.transData)
        self._opacity = alpha
        try:
            yield
        finally:
            self._opacity, self._clip = saved

    def _add(self, artist):
        self._z += 1
        artist.set_zorder(self._z)
        if isinstance(artist, PathPatch):
            self.ax.add_patch(artist)
        if self._clip is not None:
            artist.set_clip_path(self._clip)
        return artist

    # -- shapes --------------------------------------------------------------
    def path(self, pen, fill=None, stroke=None, sw=1.0, cap="butt", join="miter",
             dash=None, dash_offset=0.0, opacity=1.0, fill_opacity=1.0,
             stroke_opacity=1.0, marker_start=None, marker_end=None):
        """Fill, stroke, then markers.  fill: color, Pattern, LinearGradient or None."""
        alpha = opacity * self._opacity
        stroked = stroke is not None and sw > 0
        face = "none"
        if isinstance(fill, (Pattern, LinearGradient)):
            fill.paint(self, pen, fill_opacity * alpha)
        elif fill is not None:
            face = _rgba(fill, fill_opacity * alpha)
        if face != "none" or stroked:
            edge = _rgba(stroke, stroke_opacity * alpha) if stroked else "none"
            wedges = []
            if stroked and join == "miter":
                join, wedges = _miter_limit(pen, sw, dash, dash_offset)
            patch = PathPatch(pen.path(self._dx, self._dy), facecolor=face, edgecolor=edge,
                              linewidth=sw * PT if stroked else 0.0,
                              capstyle=cap, joinstyle=join, snap=False)
            if stroked and dash:
                patch.set_linestyle(_dash_style(dash, dash_offset))
            self._add(patch)
            for wedge in wedges:
                self._add(PathPatch(wedge.path(self._dx, self._dy), facecolor=edge,
                                    edgecolor="none", linewidth=0.0, snap=False))
        if marker_start is not None:
            marker_start.paint(self, pen, sw, False, alpha)
        if marker_end is not None:
            marker_end.paint(self, pen, sw, True, alpha)

    def rect(self, x, y, w, h, rx=0.0, ry=None, **paint):
        self.path(rect_pen(x, y, w, h, rx, ry), **paint)

    def circle(self, cx, cy, r, **paint):
        self.path(ellipse_pen(cx, cy, r, r), **paint)

    def ellipse(self, cx, cy, rx, ry, **paint):
        self.path(ellipse_pen(cx, cy, rx, ry), **paint)

    def line(self, x1, y1, x2, y2, **paint):
        self.path(Pen(x1, y1).L(x2, y2), **paint)

    # -- text ----------------------------------------------------------------
    def text(self, x, y, s, size=16.0, weight=400, fill="#000000", anchor="start",
             spacing=0.0, baseline="auto", opacity=1.0, fill_opacity=1.0, family=None,
             stroke=None, sw=0.0):
        """Text with its baseline at y.  anchor: start | middle | end.
        spacing: extra advance after every character (letter-spacing).
        baseline="middle" centres the x-height on y.

        Alignment is computed here from the font's design metrics (kerned,
        unhinted advance widths) and every string is then placed by its left pen
        position, so PNG, PDF and SVG exports all anchor text identically.

        Inline markup: *...* italic, _..._ subscript, ^...^ superscript.  Each
        marker closes only its own span, so '*R*_int_(*t*)' is an italic R, an
        upright subscript 'int', upright parentheses and an italic t.  Scripts are
        SCRIPT_SCALE of the size; italics use the italic face of the same family."""
        segments = _markup(s)
        X, Y = x + self._dx, y + self._dy
        if baseline == "middle":
            Y += _x_height_em(weight) * size / 2
        color = _rgba(fill, fill_opacity * opacity * self._opacity)
        width = _markup_width(segments, size, weight, spacing, family)
        X -= {"start": 0.0, "middle": width / 2, "end": width}[anchor]
        pen = 0.0
        for kind, part in segments:
            fam, style = _seg_font(kind, family)
            sz = size * (SCRIPT_SCALE if kind in ("sub", "sup") else 1.0)
            dy = {"sub": SUB_SHIFT * sz, "sup": -SUP_SHIFT * sz}.get(kind, 0.0)
            track = spacing if kind == "plain" else 0.0
            prop = FontProperties(family=list(fam) if fam else FONT_STACK, size=sz * PT,
                                  weight=_weight_name(weight), style=style)
            if track:
                runs = [(k, ch) for k, ch in enumerate(part) if not ch.isspace()]   # glyph by glyph
            else:
                runs = _font_runs(part, weight, fam, style)   # split where a fallback font takes over
            for k, run in runs:
                pen_x = (_advance_em(part[:k + 1], weight, fam, style)
                         - _advance_em(part[k], weight, fam, style)) * sz + k * track
                artist = self.ax.text(X + pen + pen_x, Y + dy, run, fontproperties=prop,
                                      color=color, ha="left", va="baseline")
                if stroke is not None and sw > 0:
                    artist.set_path_effects([withStroke(linewidth=sw * PT, foreground=stroke)])
                self._add(artist)
            pen += _advance_em(part, weight, fam, style) * sz + len(part) * track


_NO_HINTING = getattr(getattr(ft2font, "LoadFlags", None), "NO_HINTING", None) or ft2font.LOAD_NO_HINTING


def _weight_name(weight):
    """matplotlib weight used both to draw and to measure."""
    if isinstance(weight, (int, float)):
        return "bold" if weight >= 600 else "normal"
    return weight


def _seg_font(kind, family=None):
    """(family tuple or None, style) used to draw and to measure one markup segment."""
    fam = (family,) if isinstance(family, str) else (tuple(family) if family else None)
    return fam, ("italic" if kind == "italic" else "normal")


@lru_cache(maxsize=None)
def _metric_font(weight, family=None, style="normal"):
    """FreeType font (with fallback chain) used only for measuring text."""
    w = _weight_name(weight)
    files = []
    for fam in (family or FONT_STACK):
        try:
            f = findfont(FontProperties(family=fam, weight=w, style=style), fallback_to_default=False)
        except ValueError:
            continue
        if f not in files:
            files.append(f)
    return get_font(files or [findfont(FontProperties(weight=w, style=style))])


@lru_cache(maxsize=None)
def _ink_em(s, weight, height=False, family=None, style="normal"):
    font = _metric_font(weight, family, style)
    font.clear()
    font.set_size(1000, 72)                      # 1 px = 0.001 em: kerning stays exact
    font.set_text(s, 0.0, flags=_NO_HINTING)
    w, h = font.get_width_height()
    return (h - font.get_descent() if height else w) / 64 / 1000


def _advance_em(s, weight, family=None, style="normal"):
    """Kerned advance width of s in em (bracketed by '|' to measure pen to pen)."""
    if not s:
        return 0.0
    return (_ink_em("|" + s + "|", weight, False, family, style)
            - _ink_em("||", weight, False, family, style))


@lru_cache(maxsize=None)
def _font_runs(s, weight, family=None, style="normal"):
    """Split s into (start index, substring) runs that the primary font covers or not,
    so that no single text item mixes the main font with a fallback font.  Runs never
    begin or end with a space: SVG viewers drop such spaces, which would shift the run."""
    primary = get_font([_metric_font(weight, family, style).fname])
    runs, start = [], 0
    for i in range(1, len(s) + 1):
        if i == len(s) or ((primary.get_char_index(ord(s[i])) != 0)
                           != (primary.get_char_index(ord(s[start])) != 0)):
            runs.append((start, s[start:i]))
            start = i
    out = []
    for i, r in runs:
        lead = len(r) - len(r.lstrip())
        if r.strip():
            out.append((i + lead, r.strip()))
    return out


def _markup(s):
    """Split s into (kind, text) segments: *...* italic, _..._ subscript, ^...^
    superscript.  Each marker closes only its own span; inside a span another marker
    is literal, and a doubled marker ('**', '__', '^^') is always a literal character."""
    kinds = {"*": "italic", "_": "sub", "^": "sup"}
    out, buf, mode, i = [], [], "plain", 0
    while i < len(s):
        c = s[i]
        if c in kinds:
            if s[i + 1:i + 2] == c:
                buf.append(c)
                i += 2
                continue
            if mode == "plain":
                out.append((mode, "".join(buf)))
                buf, mode = [], kinds[c]
            elif kinds[c] == mode:
                out.append((mode, "".join(buf)))
                buf, mode = [], "plain"
            else:
                buf.append(c)
            i += 1
            continue
        buf.append(c)
        i += 1
    out.append((mode, "".join(buf)))
    return [(m, t) for m, t in out if t]


def _markup_width(segments, size, weight, spacing=0.0, family=None):
    """Advance width (design units) of marked-up segments, exactly as text() draws them."""
    total = 0.0
    for kind, part in segments:
        fam, style = _seg_font(kind, family)
        sz = size * (SCRIPT_SCALE if kind in ("sub", "sup") else 1.0)
        total += _advance_em(part, weight, fam, style) * sz
        if kind == "plain":
            total += len(part) * spacing
    return total


def _x_height_em(weight):
    return _ink_em("x", weight, height=True)


def _dash_style(dash, offset):
    """(offset, on/off sequence) in points; odd-length patterns are repeated."""
    dash = list(dash) * (2 if len(dash) % 2 else 1)
    return (offset * PT, [d * PT for d in dash])


def _seg_dirs(seg):
    """Unit tangents at the start and at the end of one segment (None if degenerate)."""
    kind, pts = seg[0], seg[1:]

    def unit(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        return (dx / n, dy / n) if n > 1e-12 else None

    start = next((d for d in (unit(pts[0], q) for q in pts[1:]) if d), None)
    end = next((d for d in (unit(q, pts[-1]) for q in reversed(pts[:-1])) if d), None)
    return start, end


def _seg_length(seg):
    pts = np.asarray(seg[1:], dtype=float)
    if seg[0] in ("L", "Z"):
        return float(np.hypot(*(pts[1] - pts[0])))
    t = np.linspace(0.0, 1.0, 65)[:, None]
    if seg[0] == "C":
        p0, p1, p2, p3 = pts
        xy = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3
    else:
        p0, p1, p2 = pts
        xy = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2
    return float(np.hypot(*np.diff(xy, axis=0).T).sum())


def _dash_on(s, dash, offset):
    if not dash:
        return True
    dash = list(dash) * (2 if len(dash) % 2 else 1)
    phase = (s + offset) % sum(dash)
    for i, d in enumerate(dash):
        if phase < d:
            return i % 2 == 0
        phase -= d
    return True


def _miter_limit(pen, sw, dash=None, dash_offset=0.0):
    """Reproduce stroke-miterlimit (matplotlib has none and draws long spikes).

    If no join is sharper than MITER_LIMIT the path keeps plain miter joins.
    Otherwise the path is stroked with bevel joins and every join that is still
    within the limit gets its miter tip back as a small filled wedge, which is
    exactly the original geometry.  Returns (joinstyle, wedges)."""
    hw = sw / 2.0
    joins = []                                     # (vertex, d_in, d_out, arc position)
    for sub in pen.subpaths:
        segs = [s for s in sub["segs"] if _seg_dirs(s)[0] is not None]
        pos, s_at = 0.0, []
        for seg in segs:
            pos += _seg_length(seg)
            s_at.append(pos)
        pairs = list(zip(segs, segs[1:], s_at))
        if sub["closed"] and len(segs) > 1:
            pairs.append((segs[-1], segs[0], None))  # closing join (dash phase ambiguous)
        for a, b, s in pairs:
            joins.append((a[-1], _seg_dirs(a)[1], _seg_dirs(b)[0], s))
    over, keep = False, []
    for v, u, w, s in joins:
        cos_t = max(-1.0, min(1.0, u[0] * w[0] + u[1] * w[1]))
        if cos_t > 1 - 1e-12:
            continue                               # straight continuation
        ratio = 1.0 / math.sqrt((1.0 + cos_t) / 2.0) if cos_t > -1 + 1e-12 else math.inf
        if ratio > MITER_LIMIT:
            over = True
        elif s is not None and _dash_on(s, dash, dash_offset):
            keep.append((v, u, w, cos_t))
    if not over:
        return "miter", []
    wedges = []
    for v, u, w, cos_t in keep:
        side = 1.0 if (u[0] * w[1] - u[1] * w[0]) > 0 else -1.0
        nu = (side * u[1], -side * u[0])           # outer normals of both segments
        nw = (side * w[1], -side * w[0])
        a = (v[0] + hw * nu[0], v[1] + hw * nu[1])
        b = (v[0] + hw * nw[0], v[1] + hw * nw[1])
        k = hw / (1.0 + cos_t)
        tip = (v[0] + k * (nu[0] + nw[0]), v[1] + k * (nu[1] + nw[1]))
        wedges.append(Pen(*a).L(*tip).L(*b).Z())
    return "bevel", wedges




def new_canvas(width, height):
    """Figure of exactly width x height design units (0.1 mm each), y pointing down."""
    fig = plt.figure(figsize=(width * UNIT_MM / 25.4, height * UNIT_MM / 25.4))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)
    ax.set_autoscale_on(False)
    ax.axis("off")
    return fig, Canvas(ax)


# =============================================================================
# Figure content
# =============================================================================
WIDTH, HEIGHT = 1780, 1080
STEM = "figure_1_multiscale_interphase"
TITLE = "Source-grounded LLM orchestration for polymer–electrolyte interphase knowledge"
DESCRIPTION = "A publication-quality schematic showing a buried, heterogeneous, dynamic, and history-dependent electrode–polymer electrolyte interphase. A source-grounded large language model retrieves and extracts fragmented multimodal evidence, binds it to context, traces claims, and flags uncertainty before addressing formation, ion transport, evolution, and failure."

# Editable vector geometry and text.
ARROW_SLATE = Marker(Pen().M(1, 1).L(11, 6).L(1, 11).Z(), fill='#334A5E', ref=(10, 6), units='strokeWidth')
ARROW_TEAL = Marker(Pen().M(1, 1).L(11, 6).L(1, 11).Z(), fill='#2A8F8B', ref=(10, 6), units='strokeWidth')
ARROW_CORAL = Marker(Pen().M(1, 1).L(11, 6).L(1, 11).Z(), fill='#D97864', ref=(10, 6), units='strokeWidth')
ARROW_EVOLUTION = Marker(Pen(0, -6.5).L(13, 0).L(0, 6.5).Z(), fill='#8B79C6', ref=(1, 0), units='userSpaceOnUse')
def _electrode_dots_tile(cv):
    cv.circle(9, 10, 3.8, fill='#8193A0')
    cv.circle(25, 24, 2.8, fill='#AAB7C0')
ELECTRODE_DOTS = Pattern(34, 34, _electrode_dots_tile, x=0, y=0)
POLYMER_CLIP = Pen().M(760, 271).H(1650).V(629).H(760).C(785, 600, 738, 573, 771, 544).C(799, 516, 742, 485, 773, 456).C(803, 428, 746, 396, 776, 367).C(802, 340, 752, 311, 760, 271).Z()


def draw(cv):
    """Draw every editable shape and label in manuscript figure order."""
    cv.rect(0, 0, 1780, 1080, fill='#FFFFFF')
    with cv.group(translate=(65, 45)):
        cv.rect(0, 0, 390, 145, rx=14, fill='#F4F8FA', stroke='#334A5E', sw=4, cap='round', join='round')
        with cv.group(translate=(24, 24)):
            cv.rect(0, 0, 88, 24, rx=5, fill='#DCE6EC', stroke='#526A7A', sw=3, cap='round', join='round')
            cv.rect(0, 33, 88, 24, rx=5, fill='#F1B19F', stroke='#526A7A', sw=3, cap='round', join='round')
            cv.rect(0, 66, 88, 24, rx=5, fill='#D7F0EC', stroke='#526A7A', sw=3, cap='round', join='round')
            cv.path(Pen(44, -5).V(34).open_arrow(), stroke='#334A5E', sw=4, cap='round', join='round')
            cv.line(9, 46, 79, 46, fill='#000000', stroke='#D97864', sw=4, dash=(9, 8))
        cv.text(140, 56, 'Buried', size=40, weight='bold', spacing=0.4, fill='#223746')
        cv.text(140, 105, 'Limited access', size=32, weight='normal', fill='#223746')
    with cv.group(translate=(475, 45)):
        cv.rect(0, 0, 410, 145, rx=14, fill='#F4F8FA', stroke='#334A5E', sw=4, cap='round', join='round')
        with cv.group(translate=(25, 21)):
            cv.path(Pen().M(0, 0).H(43).L(54, 22).L(35, 43).H(0).Z(), fill='#F4BE74', stroke='#526A7A', sw=3, cap='round', join='round')
            cv.path(Pen().M(48, 0).H(95).V(37).L(73, 48).L(54, 22).Z(), fill='#A9DCD4', stroke='#526A7A', sw=3, cap='round', join='round')
            cv.path(Pen().M(0, 48).H(35).L(54, 69).L(39, 96).H(0).Z(), fill='#9FB4E8', stroke='#526A7A', sw=3, cap='round', join='round')
            cv.path(Pen().M(35, 43).L(54, 22).L(73, 48).L(54, 69).Z(), fill='#EA917E', stroke='#526A7A', sw=3, cap='round', join='round')
            cv.path(Pen().M(73, 48).L(95, 37).V(96).H(39).L(54, 69).Z(), fill='#C8B7E8', stroke='#526A7A', sw=3, cap='round', join='round')
        cv.text(125, 51, 'Heterogeneous', size=38, weight='bold', fill='#223746')
        cv.text(125, 93, 'Local chemistry ·', size=29, weight='normal', fill='#223746')
        cv.text(125, 128, 'phase · contact', size=29, weight='normal', fill='#223746')
    with cv.group(translate=(905, 45)):
        cv.rect(0, 0, 390, 145, rx=14, fill='#F4F8FA', stroke='#334A5E', sw=4, cap='round', join='round')
        with cv.group(translate=(24, 26)):
            cv.circle(48, 48, 37, fill='#E6F4F2', stroke='#526A7A', sw=3, cap='round', join='round')
            cv.line(48, 48, 48, 21, fill='#000000', stroke='#2A8F8B', sw=5)
            cv.line(48, 48, 69, 60, fill='#000000', stroke='#D97864', sw=5)
            clock_arc = (Pen(15.2, 87.1).C(3.7, 77.5, -3, 63.1, -3, 48)
                         .C(-3, 24.9, 12.5, 4.7, 34.8, -1.3))
            cv.path(clock_arc.open_arrow(), stroke='#2A8F8B', sw=4, cap='round', join='round')
        cv.text(137, 56, 'Dynamic', size=38, weight='bold', spacing=0.4, fill='#223746')
        cv.text(137, 94, 'Reaction · transport ·', size=25, weight='normal', fill='#223746')
        cv.text(137, 128, 'mechanics', size=25, weight='normal', fill='#223746')
    with cv.group(translate=(1325, 45)):
        cv.rect(0, 0, 390, 145, rx=14, fill='#F4F8FA', stroke='#334A5E', sw=4, cap='round', join='round')
        with cv.group(translate=(20, 27)):
            cv.path(Pen(11, 69).H(105).open_arrow(), stroke='#526A7A', sw=3.5, cap='round', join='round')
            cv.path(Pen(11, 51).C(11, 5, 71, 5, 71, 51).open_arrow(), stroke='#2A8F8B', sw=4, cap='round', join='round')
            cv.circle(11, 69, 10, fill='#9FB4E8', stroke='#526A7A', sw=3, cap='round', join='round')
            cv.circle(41, 69, 10, fill='#F4BE74', stroke='#526A7A', sw=3, cap='round', join='round')
            cv.circle(71, 69, 10, fill='#EA917E', stroke='#526A7A', sw=3, cap='round', join='round')
        cv.text(137, 48, 'History-', size=34, weight='bold', fill='#223746')
        cv.text(137, 88, 'dependent', size=34, weight='bold', fill='#223746')
        cv.text(137, 126, 'Processing · cycling', size=25, weight='normal', fill='#223746')
    cv.path(Pen().M(260, 190).V(236), fill=None, stroke='#8093A0', sw=2.5, cap='round', join='round')
    cv.path(Pen().M(680, 190).V(236), fill=None, stroke='#8093A0', sw=2.5, cap='round', join='round')
    cv.path(Pen().M(1100, 190).V(236), fill=None, stroke='#8093A0', sw=2.5, cap='round', join='round')
    cv.path(Pen().M(1520, 190).V(236), fill=None, stroke='#8093A0', sw=2.5, cap='round', join='round')
    cv.rect(130, 235, 1520, 430, rx=18, fill='#FBFCFD', stroke='#334A5E', sw=4, cap='round', join='round')
    cv.path(Pen().M(160, 271).H(515).C(492, 305, 530, 335, 500, 369).C(473, 401, 522, 431, 492, 463).C(466, 491, 510, 523, 482, 553).C(458, 580, 494, 603, 470, 629).H(160).Z(), fill='#536A79', stroke='#334A5E', sw=4, cap='round', join='round')
    cv.path(Pen().M(160, 271).H(515).C(492, 305, 530, 335, 500, 369).C(473, 401, 522, 431, 492, 463).C(466, 491, 510, 523, 482, 553).C(458, 580, 494, 603, 470, 629).H(160).Z(), fill=ELECTRODE_DOTS, opacity=0.6)
    cv.circle(255, 386, 46, fill='#6E8391', stroke='#AAB7C0', sw=4)
    cv.circle(375, 500, 58, fill='#6E8391', stroke='#AAB7C0', sw=4)
    cv.circle(247, 565, 32, fill='#8396A2', stroke='#BAC4CB', sw=4)
    cv.circle(428, 372, 29, fill='#8396A2', stroke='#BAC4CB', sw=4)
    cv.text(220, 325, 'Electrode', size=40, weight='bold', spacing=0.4, fill='#FFFFFF')
    cv.path(Pen().M(515, 271).C(492, 305, 530, 335, 500, 369).C(473, 401, 522, 431, 492, 463).C(466, 491, 510, 523, 482, 553).C(458, 580, 494, 603, 470, 629).L(760, 629).C(785, 600, 738, 573, 771, 544).C(799, 516, 742, 485, 773, 456).C(803, 428, 746, 396, 776, 367).C(802, 340, 752, 311, 760, 271).Z(), fill='#F7D7CF', stroke='#334A5E', sw=4, cap='round', join='round')
    cv.path(Pen().M(521, 284).L(607, 281).L(635, 339).L(585, 392).L(505, 365).Z(), fill='#EE9B87')
    cv.path(Pen().M(607, 281).L(744, 282).L(769, 354).L(689, 385).L(635, 339).Z(), fill='#F3C575')
    # outlines of the two domains above; the edges through (635, 339) end under the label plate
    cv.path(Pen().M(689, 385).L(769, 354).L(744, 282).L(607, 281).L(521, 284).L(505, 365).L(585, 392)
            .M(607, 281).L(618.6, 305).M(585, 392).L(615.2, 360).M(689, 385).L(659.7, 360),
            fill=None, stroke='#FFFFFF', sw=5, cap='round')
    cv.path(Pen().M(505, 365).L(585, 392).L(569, 474).L(492, 462).Z(), fill='#A9DCD4', stroke='#FFFFFF', sw=5)
    cv.path(Pen().M(585, 392).L(689, 385).L(767, 449).L(680, 492).L(569, 474).Z(), fill='#C7B8E8', stroke='#FFFFFF', sw=5)
    cv.path(Pen().M(689, 385).L(769, 354).L(773, 449).L(767, 449).Z(), fill='#86CFC4', stroke='#FFFFFF', sw=5)
    cv.path(Pen().M(492, 462).L(569, 474).L(555, 562).L(477, 580).Z(), fill='#F0B49E', stroke='#FFFFFF', sw=5)
    cv.path(Pen().M(569, 474).L(680, 492).L(743, 551).L(648, 624).L(555, 562).Z(), fill='#F4CD82', stroke='#FFFFFF', sw=5)
    cv.path(Pen().M(680, 492).L(767, 449).L(771, 544).L(743, 551).Z(), fill='#94D4CB', stroke='#FFFFFF', sw=5)
    cv.path(Pen().M(477, 580).L(555, 562).L(648, 624).L(480, 626).Z(), fill='#A6B9E9', stroke='#FFFFFF', sw=5)
    cv.circle(621, 445, 11, fill='#4669A7')
    cv.circle(716, 523, 11, fill='#D75D48')
    cv.path(Pen().M(526, 515).L(548, 496).L(566, 515).L(581, 490), fill=None, stroke='#334A5E', sw=6)
    cv.path(Pen().M(659, 572).L(674, 550).L(689, 574).L(706, 548), fill=None, stroke='#334A5E', sw=6)
    cv.rect(505, 299, 248, 67, rx=12, fill='#FFFFFF', stroke='#334A5E', sw=3)
    cv.text(629, 344, 'Interphase', size=34, weight='bold', anchor='middle', fill='#223746')
    cv.path(Pen().M(760, 271).H(1650).V(629).H(760).C(785, 600, 738, 573, 771, 544).C(799, 516, 742, 485, 773, 456).C(803, 428, 746, 396, 776, 367).C(802, 340, 752, 311, 760, 271).Z(), fill='#EAF7F5', stroke='#334A5E', sw=4, cap='round', join='round')
    with cv.group(clip=POLYMER_CLIP):
        # upper chain, cut where it would pass under the label (exact sub-curves, cut ends under the plate)
        cv.path(Pen().M(825.00, 320.00).C(880.00, 276.00, 925.00, 365.00, 980.00, 321.00).C(1023.91, 285.87, 1061.44, 280.70, 1102.78, 303.96), fill=None, stroke='#2A8F8B', sw=9, cap='round')
        cv.path(Pen().M(1165.16, 347.72).C(1193.07, 361.98, 1219.18, 361.05, 1246.59, 347.72), fill=None, stroke='#2A8F8B', sw=9, cap='round')
        cv.path(Pen().M(1309.00, 303.96).C(1344.58, 281.79, 1378.34, 284.09, 1412.28, 303.96), fill=None, stroke='#2A8F8B', sw=9, cap='round')
        cv.path(Pen().M(1426.96, 313.61).C(1433.62, 318.46, 1440.29, 323.94, 1447.00, 330.00).C(1499.00, 377.00, 1555.00, 365.00, 1615.00, 314.00), fill=None, stroke='#2A8F8B', sw=9, cap='round')
        cv.path(Pen().M(810, 458).C(860, 410, 922, 498, 976, 448).S(1088, 414, 1140, 461).S(1244, 499, 1300, 449).S(1408, 417, 1465, 462).S(1554, 491, 1627, 444), fill=None, stroke='#66BEB4', sw=9, cap='round')
        cv.path(Pen().M(818, 574).C(879, 524, 931, 615, 992, 566).S(1094, 525, 1150, 576).S(1263, 613, 1314, 562).S(1416, 526, 1475, 574).S(1562, 610, 1625, 560), fill=None, stroke='#2A8F8B', sw=9, cap='round')
        cv.circle(875, 365, 15, fill='#4B6DB1', stroke='#FFFFFF', sw=4)
        cv.circle(1008, 402, 15, fill='#4B6DB1', stroke='#FFFFFF', sw=4)
        cv.circle(1169, 363, 15, fill='#4B6DB1', stroke='#FFFFFF', sw=4)
        cv.circle(1340, 392, 15, fill='#4B6DB1', stroke='#FFFFFF', sw=4)
        cv.circle(1517, 354, 15, fill='#4B6DB1', stroke='#FFFFFF', sw=4)
        cv.circle(914, 537, 15, fill='#4B6DB1', stroke='#FFFFFF', sw=4)
        cv.circle(1082, 523, 15, fill='#4B6DB1', stroke='#FFFFFF', sw=4)
        cv.circle(1232, 546, 15, fill='#4B6DB1', stroke='#FFFFFF', sw=4)
        cv.circle(1405, 515, 15, fill='#4B6DB1', stroke='#FFFFFF', sw=4)
        cv.circle(1570, 532, 15, fill='#4B6DB1', stroke='#FFFFFF', sw=4)
        cv.circle(932, 303, 13, fill='#E66D59', stroke='#FFFFFF', sw=4)
        cv.circle(1068, 352, 13, fill='#E66D59', stroke='#FFFFFF', sw=4)
        cv.circle(1250, 400, 13, fill='#E66D59', stroke='#FFFFFF', sw=4)
        cv.circle(1430, 370, 13, fill='#E66D59', stroke='#FFFFFF', sw=4)
        cv.circle(1592, 300, 13, fill='#E66D59', stroke='#FFFFFF', sw=4)
        cv.circle(850, 501, 13, fill='#E66D59', stroke='#FFFFFF', sw=4)
        cv.circle(1026, 578, 13, fill='#E66D59', stroke='#FFFFFF', sw=4)
        cv.circle(1207, 500, 13, fill='#E66D59', stroke='#FFFFFF', sw=4)
        cv.circle(1370, 583, 13, fill='#E66D59', stroke='#FFFFFF', sw=4)
        cv.circle(1525, 473, 13, fill='#E66D59', stroke='#FFFFFF', sw=4)
        with cv.group(translate=(1310, 421), opacity=0.92):
            cv.path(Pen().M(0, 0).H(184).V(121).H(0).Z(), fill='#DDE6F4', stroke='#7F93BC', sw=4, dash=(10, 8))
            cv.path(Pen().M(17, 19).L(164, 101).M(17, 58).L(112, 101).M(68, 19).L(164, 71).M(17, 101).L(111, 19).M(70, 101).L(164, 45), fill='#000000', stroke='#8299C7', sw=4, opacity=0.8)
    cv.rect(992, 294, 530, 64, rx=12, fill='#FFFFFF', stroke='#334A5E', sw=3)
    cv.text(1257, 337, 'Polymer electrolyte', size=36, weight='bold', anchor='middle', fill='#223746')
    cv.line(190, 690, 1610, 690, fill='#000000', stroke='#526A7A', sw=3, marker_end=ARROW_SLATE)
    cv.circle(260, 690, 9, fill='#526A7A')
    cv.circle(660, 690, 9, fill='#D97864')
    cv.circle(1080, 690, 9, fill='#2A8F8B')
    cv.circle(1470, 690, 9, fill='#8B79C6')
    cv.text(260, 736, 'initial contact', size=32, weight='normal', anchor='middle', fill='#223746')
    cv.text(660, 736, 'formation', size=32, weight='normal', anchor='middle', fill='#223746')
    cv.text(1080, 736, 'cycling', size=32, weight='normal', anchor='middle', fill='#223746')
    cv.text(1470, 736, 'failure', size=32, weight='normal', anchor='middle', fill='#223746')
    for start_x, end_x in ((612, 675), (1105, 1160)):
        cv.path(Pen(start_x, 880).H(end_x), stroke='#334A5E', sw=3, marker_end=ARROW_SLATE)
    with cv.group(translate=(65, 770)):
        cv.text(285, 38, 'Fragmented evidence', size=38, weight='bold', spacing=0.4, anchor='middle', fill='#223746')
        with cv.group(translate=(0, 73)):
            with cv.group(translate=(0, 0)):
                cv.rect(6, 0, 78, 94, rx=8, fill='#F4F8FA', stroke='#526A7A', sw=3, cap='round', join='round')
                cv.path(Pen().M(22, 23).H(68).M(22, 42).H(68).M(22, 61).H(52), fill='#000000', stroke='#8093A0', sw=2.5, cap='round', join='round')
                cv.path(Pen().M(53, 61).H(68).V(80).H(53).Z(), fill='#DDE6F4', stroke='#8093A0', sw=2.5, cap='round', join='round')
                cv.text(45, 136, 'Text', size=29, weight='normal', anchor='middle', fill='#223746')
            with cv.group(translate=(110, 0)):
                cv.rect(6, 0, 78, 94, rx=8, fill='#F4F8FA', stroke='#526A7A', sw=3, cap='round', join='round')
                cv.path(Pen().M(19, 74).V(22).H(71).M(22, 64).C(32, 57, 35, 72, 45, 48).C(54, 28, 61, 44, 70, 26), fill=None, stroke='#D97864', sw=4)
                cv.text(45, 136, 'Spectra', size=29, weight='normal', anchor='middle', fill='#223746')
            with cv.group(translate=(220, 0)):
                cv.rect(6, 0, 78, 94, rx=8, fill='#F4F8FA', stroke='#526A7A', sw=3, cap='round', join='round')
                cv.circle(30, 31, 13, fill='#8ECFC6')
                cv.circle(61, 25, 9, fill='#F1A08D')
                cv.path(Pen().M(19, 70).C(28, 45, 44, 80, 55, 54).C(62, 38, 69, 61, 73, 49), fill=None, stroke='#536A79', sw=5)
                cv.text(45, 136, 'Images', size=29, weight='normal', anchor='middle', fill='#223746')
            with cv.group(translate=(330, 0)):
                cv.rect(6, 0, 78, 94, rx=8, fill='#F4F8FA', stroke='#526A7A', sw=3, cap='round', join='round')
                cv.path(Pen().M(18, 69).C(32, 71, 39, 61, 47, 53).C(56, 44, 59, 42, 70, 42), fill=None, stroke='#8B79C6', sw=4)
                cv.path(Pen().M(18, 18).V(72).H(73), fill=None, stroke='#8093A0', sw=2.5, cap='round', join='round')
                cv.circle(48, 52, 6, fill='#8B79C6')
                cv.text(45, 136, 'EIS', size=29, weight='normal', anchor='middle', fill='#223746')
            with cv.group(translate=(440, 0)):
                cv.rect(6, 0, 78, 94, rx=8, fill='#F4F8FA', stroke='#526A7A', sw=3, cap='round', join='round')
                cv.circle(23, 28, 8, fill='#9FB4E8', stroke='#536A79', sw=3)
                cv.circle(63, 22, 8, fill='#9FB4E8', stroke='#536A79', sw=3)
                cv.circle(47, 48, 8, fill='#9FB4E8', stroke='#536A79', sw=3)
                cv.circle(24, 69, 8, fill='#9FB4E8', stroke='#536A79', sw=3)
                cv.circle(69, 71, 8, fill='#9FB4E8', stroke='#536A79', sw=3)
                cv.path(Pen().M(30, 28).L(55, 23).M(28, 34).L(42, 44).M(53, 52).L(65, 66).M(39, 53).L(28, 64).M(55, 46).L(63, 30), fill='#000000', stroke='#8093A0', sw=2.5, cap='round', join='round')
                cv.text(45, 136, 'Models', size=29, weight='normal', anchor='middle', fill='#223746')
    with cv.group(translate=(690, 770)):
        cv.rect(0, 0, 400, 245, rx=16, fill='#F7FAFB', stroke='#334A5E', sw=4, cap='round', join='round')
        cv.text(200, 42, 'LLM orchestrator', size=32, weight='bold', spacing=0.4, anchor='middle', fill='#223746')
        cv.text(200, 73, 'source-grounded coordination', size=25, weight='normal', anchor='middle', fill='#223746')
        cv.circle(69, 155, 53, fill='#E3EDF2', stroke='#334A5E', sw=4)
        cv.circle(69, 155, 39, fill='#536A79', stroke='#FFFFFF', sw=4)
        cv.path(Pen().M(40.85, 138.75).L(69, 122.5).L(97.15, 138.75).L(97.15, 171.25).L(69, 187.5).L(40.85, 171.25).Z(), fill=None, stroke='#A9DCD4', sw=4)
        cv.circle(40.85, 138.75, 4, fill='#F4BE74')
        cv.circle(69, 122.5, 4, fill='#A9DCD4')
        cv.circle(97.15, 138.75, 4, fill='#EE9B87')
        cv.circle(97.15, 171.25, 4, fill='#C7B8E8')
        cv.circle(69, 187.5, 4, fill='#9FB4E8')
        cv.circle(40.85, 171.25, 4, fill='#A9DCD4')
        cv.rect(43, 141, 52, 29, rx=8, fill='#FFFFFF', opacity=0.93)
        cv.text(69, 163, 'LLM', size=25, weight='bold', anchor='middle', fill='#223746')
        cv.path(Pen().M(122, 103).H(139).M(122, 137).H(139).M(122, 171).H(139).M(122, 205).H(139), fill='#000000', stroke='#8093A0', sw=2.5, cap='round', join='round')
        cv.rect(139, 87, 231, 32, rx=9, fill='#DDE6F4', stroke='#70879B', sw=2.5)
        cv.text(254.5, 111, 'retrieve · extract', size=26, weight='normal', anchor='middle', fill='#223746')
        cv.rect(139, 121, 231, 32, rx=9, fill='#F7D8B1', stroke='#B98A49', sw=2.5)
        cv.text(254.5, 145, 'bind context', size=26, weight='normal', anchor='middle', fill='#223746')
        cv.rect(139, 155, 231, 32, rx=9, fill='#D8F0EC', stroke='#4B9E95', sw=2.5)
        cv.text(254.5, 179, 'trace claims', size=26, weight='normal', anchor='middle', fill='#223746')
        cv.rect(139, 189, 231, 32, rx=9, fill='#E7DFF5', stroke='#8B79C6', sw=2.5)
        cv.text(254.5, 213, 'flag uncertainty', size=26, weight='normal', anchor='middle', fill='#223746')
    with cv.group(translate=(1170, 770)):
        cv.text(304, 38, 'Scientific questions', size=38, weight='bold', spacing=0.4, anchor='middle', fill='#223746')
        with cv.group(translate=(0, 67)):
            cv.rect(0, 0, 298, 76, rx=14, fill='#FBE4DD', stroke='#D97864', sw=3)
            cv.circle(42, 38, 18, fill='#D97864')
            cv.path(Pen().M(33, 38).H(51).M(42, 29).V(47), fill='#000000', stroke='#FFFFFF', sw=5, cap='round')
            cv.text(166, 50, 'Formation', size=36, weight='bold', anchor='middle', fill='#223746')
        with cv.group(translate=(310, 67)):
            cv.rect(0, 0, 298, 76, rx=14, fill='#DDF2EF', stroke='#2A8F8B', sw=3)
            cv.circle(29, 38, 11, fill='#4B6DB1')
            cv.circle(57, 38, 11, fill='#E66D59')
            cv.line(24, 61, 66, 61, fill='#000000', stroke='#2A8F8B', sw=4, cap='round')
            cv.path(Pen().M(60, 55).L(69, 61).L(60, 67).Z(), fill='#2A8F8B')
            cv.text(183, 50, 'Ion transport', size=36, weight='bold', anchor='middle', fill='#223746')
        with cv.group(translate=(0, 157)):
            cv.rect(0, 0, 298, 76, rx=14, fill='#EAE5F7', stroke='#8B79C6', sw=3)
            cv.path(Pen(22, 52).C(30.3, 22.6, 54.6, 19.4, 68.6, 42.4),
                    stroke='#8B79C6', sw=5, marker_end=ARROW_EVOLUTION)
            cv.text(174, 50, 'Evolution', size=36, weight='bold', anchor='middle', fill='#223746')
        with cv.group(translate=(310, 157)):
            cv.rect(0, 0, 298, 76, rx=14, fill='#F3E6C9', stroke='#B98A49', sw=3)
            cv.path(Pen().M(47, 13).L(36, 33).L(52, 43).L(39, 64).L(66, 43).L(53, 34).L(66, 13), fill='#D97864', stroke='#334A5E', sw=3)
            cv.text(166, 50, 'Failure', size=36, weight='bold', anchor='middle', fill='#223746')
    cv.text(890, 1060, '', size=34, weight='bold', anchor='middle', fill='#223746')
    cv.text(20, 82, 'a', size=38, weight='bold', fill='#223746')
    cv.text(20, 292, 'b', size=38, weight='bold', fill='#223746')
    cv.text(20, 808, 'c', size=38, weight='bold', fill='#223746')


def build_figure():
    """Draw the figure; call inside `matplotlib.rc_context(RC_PARAMS)`."""
    fig, cv = new_canvas(WIDTH, HEIGHT)
    draw(cv)
    return fig


def main(argv=None):
    ap = argparse.ArgumentParser(description=TITLE)
    ap.add_argument("--outdir", type=FilePath, default=FilePath(__file__).resolve().parent)
    ap.add_argument("--stem", default=STEM, help="output file name without extension")
    ap.add_argument("--formats", nargs="+", default=["svg", "pdf", "png"],
                    choices=["svg", "pdf", "png", "tiff"])
    ap.add_argument("--dpi", type=int, default=600, help="raster resolution")
    ap.add_argument("--show", action="store_true", help="also open a window")
    args = ap.parse_args(argv)
    with mpl.rc_context({**RC_PARAMS, "svg.hashsalt": STEM}):
        fig = build_figure()
        args.outdir.mkdir(parents=True, exist_ok=True)
        for ext in args.formats:
            out = args.outdir / f"{args.stem}.{ext}"
            kw = {"dpi": args.dpi}
            if ext == "svg":
                kw["metadata"] = {"Title": TITLE, "Description": DESCRIPTION, "Date": None}
            elif ext == "pdf":
                kw["metadata"] = {"Title": TITLE, "Subject": DESCRIPTION, "CreationDate": None}
            elif ext == "tiff":
                kw["pil_kwargs"] = {"compression": "tiff_lzw"}
            fig.savefig(out, **kw)
            print("wrote", out)
        if args.show:
            plt.show()
        plt.close(fig)


if __name__ == "__main__":
    main()
