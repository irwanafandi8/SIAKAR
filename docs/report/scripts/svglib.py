"""Pustaka kecil pembuat SVG deterministik untuk diagram SIAKAR.

Semua bentuk dihitung dari koordinat eksplisit; lebar teks diperkirakan
agar kotak otomatis cukup lebar (tidak ada teks terpotong).
"""
import math
from xml.sax.saxutils import escape

FONT = "Segoe UI, Arial, Helvetica, sans-serif"
INK = "#1E1E49"
GREEN = "#338F4A"
GREY = "#5B5B7A"
LINE = "#2B2B4F"

_NARROW = set("il.,;:'|!()[]{} /\\-tfjI1")
_WIDE = set("mwMW@%")


def tw(s, size=14, bold=False):
    """Perkiraan lebar teks (px), sedikit konservatif."""
    w = 0.0
    for ch in s:
        if ch in _WIDE:
            w += 0.86
        elif ch in _NARROW:
            w += 0.34
        elif ch.isupper() or ch.isdigit():
            w += 0.64
        else:
            w += 0.56
    return w * size * (1.07 if bold else 1.0)


class Canvas:
    def __init__(self, w, h, title=None):
        self.w, self.h = w, h
        self.el = []
        self.defs = []
        self._marker_defs()
        if title:
            self.text(w / 2, 34, title, size=24, bold=True, anchor="middle")

    # ---------------------------------------------------------- markers
    def _marker_defs(self):
        c = LINE
        self.defs.append(
            f'<marker id="aF" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" orient="auto-start-reverse">'
            f'<path d="M0,0 L12,6 L0,12 z" fill="{c}"/></marker>'
            f'<marker id="aO" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" orient="auto-start-reverse">'
            f'<path d="M1,1 L11,6 L1,11" fill="none" stroke="{c}" stroke-width="1.6"/></marker>'
            f'<marker id="aT" viewBox="0 0 16 16" refX="15" refY="8" markerWidth="16" markerHeight="16" orient="auto-start-reverse">'
            f'<path d="M1,1 L15,8 L1,15 z" fill="#fff" stroke="{c}" stroke-width="1.5"/></marker>'
            f'<marker id="aDo" viewBox="0 0 20 12" refX="19" refY="6" markerWidth="20" markerHeight="12" orient="auto-start-reverse">'
            f'<path d="M1,6 L10,1 L19,6 L10,11 z" fill="#fff" stroke="{c}" stroke-width="1.5"/></marker>'
            f'<marker id="aDf" viewBox="0 0 20 12" refX="19" refY="6" markerWidth="20" markerHeight="12" orient="auto-start-reverse">'
            f'<path d="M1,6 L10,1 L19,6 L10,11 z" fill="{c}" stroke="{c}" stroke-width="1.5"/></marker>'
        )

    # ---------------------------------------------------------- primitives
    def add(self, s):
        self.el.append(s)

    def rect(self, x, y, w, h, fill="#fff", stroke=LINE, sw=1.6, rx=0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def ellipse(self, cx, cy, rx, ry, fill="#fff", stroke=LINE, sw=1.6, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def poly(self, pts, fill="#fff", stroke=LINE, sw=1.6, close=True, dash=None):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        tag = "polygon" if close else "polyline"
        self.add(f'<{tag} points="{p}" fill="{fill if close else "none"}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{d}/>')

    def line(self, x1, y1, x2, y2, stroke=LINE, sw=1.6, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=15, bold=False, anchor="start", fill=INK, italic=False, underline=False):
        """Satu baris teks; y = garis dasar."""
        w = "700" if bold else "400"
        st = ' font-style="italic"' if italic else ""
        ul = ' text-decoration="underline"' if underline else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" fill="{fill}"{st}{ul}>{escape(s)}</text>')

    def mtext(self, cx, cy, lines, size=15, bold=False, anchor="middle", fill=INK, lh=None):
        """Teks multi-baris berpusat vertikal di cy."""
        if isinstance(lines, str):
            lines = lines.split("\n")
        lh = lh or size * 1.28
        y0 = cy - lh * (len(lines) - 1) / 2 + size * 0.35
        for i, ln in enumerate(lines):
            self.text(cx, y0 + i * lh, ln, size=size, bold=bold, anchor=anchor, fill=fill)

    def label(self, cx, cy, lines, size=13, fill=INK, pad=3, bg="#fff"):
        """Label dengan latar putih agar tidak ditabrak garis."""
        if isinstance(lines, str):
            lines = lines.split("\n")
        lh = size * 1.25
        wmax = max(tw(l, size) for l in lines) + 2 * pad
        hh = lh * len(lines) + 2 * pad - 2
        self.rect(cx - wmax / 2, cy - hh / 2, wmax, hh, fill=bg, stroke="none", sw=0, rx=3)
        self.mtext(cx, cy, lines, size=size, fill=fill, lh=lh)
        return wmax, hh

    def arrow(self, pts, head="aF", tail=None, dash=None, sw=1.6, stroke=LINE):
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        me = f' marker-end="url(#{head})"' if head else ""
        ms = f' marker-start="url(#{tail})"' if tail else ""
        self.add(f'<polyline points="{p}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{d}{me}{ms}/>')

    # ---------------------------------------------------------- shapes
    def box(self, cx, cy, lines, w=None, h=None, size=14, bold=False, fill="#fff", stroke=LINE, rx=0, minw=60, padx=14, dash=None):
        if isinstance(lines, str):
            lines = lines.split("\n")
        lh = size * 1.28
        w = w or max(minw, max(tw(l, size, bold) for l in lines) + 2 * padx)
        h = h or lh * len(lines) + 18
        self.rect(cx - w / 2, cy - h / 2, w, h, fill=fill, stroke=stroke, rx=rx, dash=dash)
        self.mtext(cx, cy, lines, size=size, bold=bold)
        return Shape(cx, cy, w, h)

    def stickman(self, cx, top, name, size=15, scale=1.0):
        s = scale
        r = 11 * s
        self.ellipse(cx, top + r, r, r, fill="#fff")
        self.line(cx, top + 2 * r, cx, top + 2 * r + 30 * s)
        self.line(cx - 20 * s, top + 2 * r + 12 * s, cx + 20 * s, top + 2 * r + 12 * s)
        self.line(cx, top + 2 * r + 30 * s, cx - 16 * s, top + 2 * r + 56 * s)
        self.line(cx, top + 2 * r + 30 * s, cx + 16 * s, top + 2 * r + 56 * s)
        self.mtext(cx, top + 2 * r + 56 * s + 20, name, size=size, bold=True)
        return Shape(cx, top + (2 * r + 56 * s) / 2, 44 * s, 2 * r + 56 * s + 30)

    def cylinder(self, cx, cy, lines, w=None, h=None, size=14, fill="#fff"):
        if isinstance(lines, str):
            lines = lines.split("\n")
        lh = size * 1.28
        w = w or max(tw(l, size) for l in lines) + 36
        h = h or lh * len(lines) + 44
        ry = 10
        x, y = cx - w / 2, cy - h / 2
        self.add(f'<path d="M{x:.1f},{y+ry:.1f} L{x:.1f},{y+h-ry:.1f} A{w/2:.1f},{ry} 0 0 0 {x+w:.1f},{y+h-ry:.1f} L{x+w:.1f},{y+ry:.1f} Z" fill="{fill}" stroke="{LINE}" stroke-width="1.6"/>')
        self.ellipse(cx, y + ry, w / 2, ry, fill=fill)
        self.mtext(cx, cy + ry / 2, lines, size=size, lh=lh)
        return Shape(cx, cy, w, h)

    def terminator(self, cx, cy, s, size=14, w=None, h=40, fill="#E3F3E7"):
        w = w or tw(s, size, True) + 40
        self.rect(cx - w / 2, cy - h / 2, w, h, fill=fill, rx=h / 2)
        self.mtext(cx, cy, s, size=size, bold=True)
        return Shape(cx, cy, w, h)

    def para(self, cx, cy, lines, size=14, w=None, h=None, sk=18, fill="#fff"):
        """Jajar genjang (input/output)."""
        if isinstance(lines, str):
            lines = lines.split("\n")
        lh = size * 1.28
        w = w or max(tw(l, size) for l in lines) + 2 * sk + 20
        h = h or lh * len(lines) + 20
        pts = [(cx - w / 2 + sk, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2 - sk, cy + h / 2), (cx - w / 2, cy + h / 2)]
        self.poly(pts, fill=fill)
        self.mtext(cx, cy, lines, size=size, lh=lh)
        return Shape(cx, cy, w, h)

    def trapezoid(self, cx, cy, lines, size=14, w=None, h=None, fill="#fff"):
        """Manual input: sisi atas miring."""
        if isinstance(lines, str):
            lines = lines.split("\n")
        lh = size * 1.28
        w = w or max(tw(l, size) for l in lines) + 50
        h = h or lh * len(lines) + 22
        pts = [(cx - w / 2, cy - h / 2 + 14), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
        self.poly(pts, fill=fill)
        self.mtext(cx, cy + 5, lines, size=size, lh=lh)
        return Shape(cx, cy, w, h)

    def predefined(self, cx, cy, lines, size=14, w=None, h=None, fill="#EAF2FB"):
        if isinstance(lines, str):
            lines = lines.split("\n")
        lh = size * 1.28
        w = w or max(tw(l, size) for l in lines) + 56
        h = h or lh * len(lines) + 20
        self.rect(cx - w / 2, cy - h / 2, w, h, fill=fill)
        self.line(cx - w / 2 + 12, cy - h / 2, cx - w / 2 + 12, cy + h / 2)
        self.line(cx + w / 2 - 12, cy - h / 2, cx + w / 2 - 12, cy + h / 2)
        self.mtext(cx, cy, lines, size=size, lh=lh)
        return Shape(cx, cy, w, h)

    def decision(self, cx, cy, lines, size=14, w=None, h=None, fill="#FFF6DC"):
        if isinstance(lines, str):
            lines = lines.split("\n")
        lh = size * 1.28
        tw_ = max(tw(l, size) for l in lines)
        w = w or tw_ * 1.55 + 30
        h = h or max(lh * len(lines) * 1.7 + 14, 70)
        self.poly([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)], fill=fill)
        self.mtext(cx, cy, lines, size=size, lh=lh)
        return Shape(cx, cy, w, h)

    def display(self, cx, cy, lines, size=14, w=None, h=None, fill="#fff"):
        """Simbol Display (layar)."""
        if isinstance(lines, str):
            lines = lines.split("\n")
        lh = size * 1.28
        w = w or max(tw(l, size) for l in lines) + 70
        h = h or lh * len(lines) + 22
        x0, x1 = cx - w / 2, cx + w / 2
        y0, y1 = cy - h / 2, cy + h / 2
        self.add(f'<path d="M{x0:.1f},{cy:.1f} L{x0+26:.1f},{y0:.1f} L{x1-30:.1f},{y0:.1f} Q{x1+6:.1f},{y0:.1f} {x1+6:.1f},{cy:.1f} Q{x1+6:.1f},{y1:.1f} {x1-30:.1f},{y1:.1f} L{x0+26:.1f},{y1:.1f} Z" fill="{fill}" stroke="{LINE}" stroke-width="1.6"/>')
        self.mtext(cx + 2, cy, lines, size=size, lh=lh)
        return Shape(cx, cy, w + 6, h)

    def actor_text(self, *a, **k):
        return self.stickman(*a, **k)

    # ---------------------------------------------------------- output
    def svg(self):
        body = "\n".join(self.el)
        defs = "".join(self.defs)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                f'<defs>{defs}</defs><rect width="100%" height="100%" fill="#ffffff"/>{body}</svg>')

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.svg())


class Shape:
    """Kotak pembatas sederhana untuk menghitung titik sambung."""

    def __init__(self, cx, cy, w, h):
        self.cx, self.cy, self.w, self.h = cx, cy, w, h

    @property
    def l(self): return self.cx - self.w / 2
    @property
    def r(self): return self.cx + self.w / 2
    @property
    def t(self): return self.cy - self.h / 2
    @property
    def b(self): return self.cy + self.h / 2

    def top(self, dx=0): return (self.cx + dx, self.t)
    def bot(self, dx=0): return (self.cx + dx, self.b)
    def left(self, dy=0): return (self.l, self.cy + dy)
    def right(self, dy=0): return (self.r, self.cy + dy)


def circle_edge(cx, cy, r, tx, ty):
    """Titik di keliling lingkaran searah (tx,ty)."""
    a = math.atan2(ty - cy, tx - cx)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


def rect_edge(sh, tx, ty):
    """Titik di tepi persegi panjang searah (tx,ty) dari pusatnya."""
    dx, dy = tx - sh.cx, ty - sh.cy
    if dx == 0 and dy == 0:
        return (sh.cx, sh.cy)
    sx = (sh.w / 2) / abs(dx) if dx else 1e9
    sy = (sh.h / 2) / abs(dy) if dy else 1e9
    s = min(sx, sy)
    return (sh.cx + dx * s, sh.cy + dy * s)
