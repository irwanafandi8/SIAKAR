"""Pustaka bantu UML Sequence Diagram: Actor, Lifeline, Activation Bar,
Synchronous/Return/Self Message, serta Combined Fragment (alt / opt)."""
from svglib import Canvas, tw, INK, GREY, LINE


class SeqDiagram:
    def __init__(self, w, h, title, subtitle, participants, top_y=105, bottom_y=None):
        """participants: list of (key, label, is_actor, cx)"""
        self.c = Canvas(w, h, title)
        if subtitle:
            self.c.text(w / 2, 58, subtitle, size=13.5, anchor="middle", fill=GREY)
        self.top_y = top_y
        self.head_bot = top_y + 92
        self.bottom_y = bottom_y or (h - 58)
        self.x = {}
        self.lifelines = participants
        self._activations = []
        self._fragments = []
        self._messages = []

        for key, label, is_actor, cx in participants:
            self.x[key] = cx

    def activate(self, key, y1, y2, level=0, fill="#DCE8F8"):
        self._activations.append((key, y1, y2, level, fill))

    def msg(self, src, dst, y, text, ret=False, src_lvl=0, dst_lvl=0):
        self._messages.append(("msg", src, dst, y, text, ret, src_lvl, dst_lvl))

    def self_msg(self, key, y, text, h=28, lvl=0):
        self._messages.append(("self", key, y, text, h, lvl))

    def fragment(self, op, k_left, k_right, y1, y2, guards, pad=36):
        """guards: list of (y_guard_top, guard_text). First is top section; subsequent draw dashed divider at y_guard_top."""
        self._fragments.append((op, k_left, k_right, y1, y2, guards, pad))

    def section_banner(self, y, text):
        self._messages.append(("banner", y, text))

    def render(self):
        c = self.c
        # 1. Gambar header objek/aktor dan garis putus-putus lifeline
        for key, label, is_actor, cx in self.lifelines:
            if is_actor:
                c.stickman(cx, self.top_y - 6, label, size=12.5, scale=0.78)
            else:
                lines = label.split("\n")
                wbox = max(140, max(tw(l, 12.5, True) for l in lines) + 28)
                hbox = 54 if len(lines) > 1 else 42
                cy = self.top_y + 38
                c.rect(cx - wbox / 2, cy - hbox / 2, wbox, hbox, fill="#F1F7EF", stroke=LINE, sw=1.8, rx=4)
                for idx, ln in enumerate(lines):
                    yy = cy - (len(lines) - 1) * 8 + idx * 17 + 4
                    c.text(cx, yy, ln, size=12.5, bold=(idx == 0), anchor="middle", underline=(idx == 0))
            c.line(cx, self.head_bot, cx, self.bottom_y, stroke="#6E738D", sw=1.5, dash="7 5")
            # Kotak penutup kecil di ujung bawah lifeline
            c.rect(cx - 18, self.bottom_y, 36, 8, fill="#DCE3DC", stroke=LINE, sw=1.2)

        # 2. Gambar Activation Bars terlebih dahulu agar tidak menutupi label guard fragment
        bar_w = 14
        for key, y1, y2, lvl, fill in self._activations:
            cx = self.x[key] + lvl * 7
            c.rect(cx - bar_w / 2, y1, bar_w, y2 - y1, fill=fill, stroke=LINE, sw=1.4)

        # 3. Gambar Combined Fragments beserta tab operator dan guard di atas Activation Bars
        for op, k_left, k_right, y1, y2, guards, pad in self._fragments:
            x1 = self.x[k_left] - pad
            x2 = self.x[k_right] + pad
            c.rect(x1, y1, x2 - x1, y2 - y1, fill="none", stroke=INK, sw=1.8)
            tw_op = max(48, tw(op, 12.5, True) + 24)
            th_op = 24
            c.poly([
                (x1, y1),
                (x1 + tw_op, y1),
                (x1 + tw_op, y1 + th_op - 7),
                (x1 + tw_op - 9, y1 + th_op),
                (x1, y1 + th_op),
            ], fill="#FFF1D6", stroke=INK, sw=1.6)
            c.text(x1 + (tw_op - 4) / 2, y1 + 16, op, size=12.5, bold=True, anchor="middle", fill="#9A5B00")

            for idx, (gy, gtext) in enumerate(guards):
                if idx == 0:
                    gx = x1 + tw_op + 16 + tw(gtext, 11.8) / 2
                    c.label(gx, y1 + 13, gtext, size=11.8, fill="#9A5B00", pad=3, bg="#FFFDF5")
                else:
                    c.line(x1, gy, x2, gy, stroke=INK, sw=1.5, dash="8 5")
                    gx = x1 + tw_op + 16 + tw(gtext, 11.8) / 2
                    c.label(gx, gy + 15, gtext, size=11.8, fill="#9A5B00", pad=3, bg="#FFFDF5")

        # 4. Gambar Messages & Self-Messages
        for item in self._messages:
            kind = item[0]
            if kind == "banner":
                _, y, text = item
                x_min = min(self.x.values()) - 55
                x_max = max(self.x.values()) + 55
                c.rect(x_min, y - 16, x_max - x_min, 30, fill="#1E1E49", stroke=INK, sw=1.4, rx=5)
                c.text((x_min + x_max) / 2, y + 4, text, size=13, bold=True, anchor="middle", fill="#ffffff")
            elif kind == "msg":
                _, src, dst, y, text, ret, sl, dl = item
                xs = self.x[src] + sl * 7
                xd = self.x[dst] + dl * 7
                if xd > xs:
                    x_start = xs + 7
                    x_end = xd - 7
                else:
                    x_start = xs - 7
                    x_end = xd + 7
                head = "aO" if ret else "aF"
                dash = "6 4" if ret else None
                col = "#4A5568" if ret else LINE
                c.arrow([(x_start, y), (x_end, y)], head=head, dash=dash, sw=1.6, stroke=col)
                mx = (x_start + x_end) / 2
                c.label(mx, y - 12, text, size=11.8, fill=("#3B4256" if ret else INK), pad=2)
            elif kind == "self":
                _, key, y, text, h, lvl = item
                xs = self.x[key] + lvl * 7 + 7
                loop_w = 46
                c.arrow([(xs, y), (xs + loop_w, y), (xs + loop_w, y + h), (xs + 2, y + h)], head="aF", sw=1.6)
                w_txt = tw(text, 11.8)
                c.label(xs + loop_w + 10 + w_txt / 2, y + h / 2, text, size=11.8, pad=2)

        return c
