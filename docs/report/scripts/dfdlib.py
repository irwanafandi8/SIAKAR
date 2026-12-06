"""Pustaka DFD (notasi Yourdon & DeMarco): proses lingkaran, entitas persegi,
data store dua garis sejajar, aliran data berlabel."""
import math
from svglib import Canvas, tw, INK, LINE


class Node:
    cx = cy = 0

    def contains(self, x, y):
        raise NotImplementedError

    @property
    def t(self): return self.cy - getattr(self, "h", 2 * getattr(self, "r", 0)) / 2

    @property
    def b(self): return self.cy + getattr(self, "h", 2 * getattr(self, "r", 0)) / 2

    @property
    def l(self): return self.cx - getattr(self, "w", 2 * getattr(self, "r", 0)) / 2

    @property
    def r_(self): return self.cx + getattr(self, "w", 2 * getattr(self, "r", 0)) / 2


class Proc(Node):
    def __init__(self, c, cx, cy, r, pid, name, size=13.5, fill="#E3F3E7"):
        self.cx, self.cy, self.r = cx, cy, r
        c.ellipse(cx, cy, r, r, fill=fill, sw=2)
        c.line(cx - r * 0.86, cy - r * 0.38, cx + r * 0.86, cy - r * 0.38, sw=1.2)
        c.text(cx, cy - r * 0.38 - 8, pid, size=size + 1, bold=True, anchor="middle")
        lines = name.split("\n")
        lh = size * 1.25
        y0 = cy - r * 0.38 + 14 + size * 0.7
        for i, ln in enumerate(lines):
            c.text(cx, y0 + i * lh, ln, size=size, bold=False, anchor="middle")

    def contains(self, x, y):
        return (x - self.cx) ** 2 + (y - self.cy) ** 2 <= self.r ** 2


class Ent(Node):
    def __init__(self, c, cx, cy, name, w=None, h=None, size=14.5):
        lines = name.split("\n")
        self.w = w or max(tw(l, size, True) for l in lines) + 36
        self.h = h or size * 1.3 * len(lines) + 30
        self.cx, self.cy = cx, cy
        c.rect(cx - self.w / 2, cy - self.h / 2, self.w, self.h, fill="#FDEBD3", sw=2)
        c.mtext(cx, cy, lines, size=size, bold=True)

    def contains(self, x, y):
        return abs(x - self.cx) <= self.w / 2 and abs(y - self.cy) <= self.h / 2


class Store(Node):
    def __init__(self, c, cx, cy, sid, name, w=None, h=None, size=13):
        lines = name.split("\n")
        self.w = w or max(tw(l, size) for l in lines) + 76
        self.h = h or max(44, size * 1.28 * len(lines) + 18)
        self.cx, self.cy = cx, cy
        x0, y0 = cx - self.w / 2, cy - self.h / 2
        c.rect(x0, y0, self.w, self.h, fill="#EAF2FB", stroke="none", sw=0)
        c.line(x0, y0, x0 + self.w, y0, sw=2)
        c.line(x0, y0 + self.h, x0 + self.w, y0 + self.h, sw=2)
        c.line(x0 + 44, y0, x0 + 44, y0 + self.h, sw=1.4)
        c.text(x0 + 22, cy + 5, sid, size=size + 1, bold=True, anchor="middle")
        c.mtext(x0 + 44 + (self.w - 44) / 2, cy, lines, size=size)

    def contains(self, x, y):
        return abs(x - self.cx) <= self.w / 2 and abs(y - self.cy) <= self.h / 2


def _clip(shape, p_in, p_out):
    """Titik perpotongan segmen (p_in dalam bentuk, p_out di luar) dengan batas bentuk."""
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        x = p_in[0] + (p_out[0] - p_in[0]) * m
        y = p_in[1] + (p_out[1] - p_in[1]) * m
        if shape.contains(x, y):
            lo = m
        else:
            hi = m
    m = hi
    return (p_in[0] + (p_out[0] - p_in[0]) * m, p_in[1] + (p_out[1] - p_in[1]) * m)


def flow(c, a, b, label=None, off=0.0, t=0.5, side=1, dash=None, size=12.5, lab_dx=0, lab_dy=0, onbar=False):
    """Aliran data a -> b (garis lurus). off = geser sejajar (px); side=+1/-1 sisi label."""
    dx, dy = b.cx - a.cx, b.cy - a.cy
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    sa = (a.cx + nx * off, a.cy + ny * off)
    sb = (b.cx + nx * off, b.cy + ny * off)
    p0 = _clip(a, sa, sb)
    p1 = _clip(b, sb, sa)
    c.arrow([p0, p1], head="aF", dash=dash, sw=1.7)
    if label:
        lines = label.split("\n") if isinstance(label, str) else label
        lh = size * 1.25
        wmax = max(tw(l, size) for l in lines) + 8
        hh = lh * len(lines) + 4
        mx = p0[0] + (p1[0] - p0[0]) * t
        my = p0[1] + (p1[1] - p0[1]) * t
        if onbar:
            cx, cy = mx, my
        else:
            # geser label ke sisi normal, cukup jauh agar tidak menimpa garis
            ext = abs(nx) * wmax / 2 + abs(ny) * hh / 2 + 5
            cx, cy = mx + nx * side * ext, my + ny * side * ext
        c.label(cx + lab_dx, cy + lab_dy, lines, size=size)
    return p0, p1
