"""01 - Gantt Chart WBS Fase 1-4 (T-101 .. T-408), dibaca dari TASKS.md."""
import os
import re
from svglib import Canvas, tw, INK, GREEN, GREY

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

# (hari mulai, hari selesai) pada kalender 28 hari (4 minggu)
SCHED = {
    101: (1, 1), 102: (1, 2), 103: (2, 4), 104: (2, 4), 105: (3, 5), 106: (4, 6), 107: (5, 6), 108: (6, 7),
    111: (1, 2), 112: (2, 4), 113: (4, 5), 121: (2, 3), 122: (4, 6), 131: (6, 7), 132: (7, 7),
    201: (8, 9), 202: (9, 12), 203: (11, 13), 204: (12, 14), 205: (10, 13),
    211: (8, 10), 212: (10, 11), 213: (11, 13), 221: (12, 14), 222: (8, 10), 223: (11, 14),
    231: (8, 9), 232: (10, 12), 233: (13, 14),
    301: (15, 18), 302: (17, 19), 303: (15, 19), 304: (19, 21), 311: (15, 16), 321: (17, 20),
    331: (15, 17), 332: (18, 20), 333: (20, 21), 334: (18, 21),
    401: (22, 23), 402: (23, 24), 403: (22, 24), 404: (22, 25), 405: (23, 25), 406: (24, 25),
    407: (25, 26), 408: (26, 28),
}
COLORS = {"ML": "#7B5EA7", "MOB": "#2E86AB", "BE": "#E08A1E", "ADM": "#338F4A", "DOC": "#8A8AA8",
          "ALL": "#C0392B", "ADM+DOC": "#338F4A", "ML+MOB": "#4A6FA5"}


def parse_tasks():
    rows = []
    for line in open(os.path.join(ROOT, "docs", "project-kit", "TASKS.md"), encoding="utf-8"):
        m = re.match(r"\|\s*(T-(\d{3}))\s*\|\s*([A-Z+]+)\s*\|\s*(.*?)\s*\|", line)
        if not m:
            continue
        name = m.group(4)
        done = "✅" in name
        name = re.sub(r"[✅*`]", "", name).strip()
        name = re.sub(r"\s+", " ", name)
        rows.append((m.group(1), int(m.group(2)), m.group(3), name, done))
    return rows


def short(s, maxw, size):
    if tw(s, size) <= maxw:
        return s
    while tw(s + "…", size) > maxw and len(s) > 5:
        s = s[:-1]
    return s.rstrip() + "…"


def build(out):
    rows = parse_tasks()
    rows = [r for r in rows if r[1] in SCHED]
    W, X0, XC, DAY = 1500, 20, 770, 26.0
    top, RH = 130, 22
    H = top + RH * len(rows) + 120
    c = Canvas(W, H, "Gantt Chart — Jadwal Pelaksanaan Proyek SIAKAR (WBS Fase 1–4)")
    c.text(W / 2, 58, "Minggu 1 Fondasi & Data · Minggu 2 Model & Fitur Inti · Minggu 3 Integrasi · Minggu 4 Stabilisasi & Demo", size=14, anchor="middle", fill=GREY)
    # header minggu
    fases = ["Fase 1 — Minggu 1", "Fase 2 — Minggu 2", "Fase 3 — Minggu 3", "Fase 4 — Minggu 4"]
    for i, f in enumerate(fases):
        x = XC + i * 7 * DAY
        c.rect(x, 78, 7 * DAY, 26, fill=INK, stroke="#fff", sw=1)
        c.mtext(x + 3.5 * DAY, 91, f.replace("Fase ", "F").replace(" — ", " "), size=12, bold=True, fill="#fff") if False else c.text(x + 3.5 * DAY, 96, f, size=12, bold=True, anchor="middle", fill="#fff")
    for d in range(28):
        x = XC + d * DAY
        c.rect(x, 104, DAY, 20, fill="#F1F7EF" if (d // 7) % 2 == 0 else "#E6EEE8", stroke="#CFDDD2", sw=0.8)
        c.text(x + DAY / 2, 118, str(d + 1), size=11, anchor="middle", fill=GREY)
    c.text(X0, 118, "ID & Tugas WBS", size=13, bold=True)
    c.text(XC - 8, 96, "Jalur", size=12, bold=True, anchor="end", fill=GREY)
    # grid
    for i, (tid, num, jalur, name, done) in enumerate(rows):
        y = top + i * RH
        if i % 2 == 0:
            c.rect(X0 - 6, y, W - X0 - 14, RH, fill="#FAFCF9", stroke="none", sw=0)
        newweek = i > 0 and rows[i - 1][1] // 100 != num // 100
        if newweek:
            c.line(X0 - 6, y, W - 20, y, stroke="#9AA9A0", sw=1.2)
        label = f"{tid}  {name}"
        c.text(X0, y + 15, short(label, XC - X0 - 50, 12.5), size=12.5)
        c.text(XC - 8, y + 15, jalur, size=10.5, anchor="end", fill=GREY)
        s, e = SCHED[num]
        bx = XC + (s - 1) * DAY + 1.5
        bw = (e - s + 1) * DAY - 3
        col = COLORS.get(jalur, "#888")
        if done:
            c.rect(bx, y + 4, bw, RH - 8, fill=col, stroke=col, rx=3)
        else:
            c.rect(bx, y + 4, bw, RH - 8, fill="#fff", stroke=col, sw=2, rx=3, dash="4 2")
    # garis pemisah minggu vertikal
    for i in range(5):
        x = XC + i * 7 * DAY
        c.line(x, 104, x, top + RH * len(rows), stroke="#9AA9A0", sw=1.2)
    # legenda
    ly = top + RH * len(rows) + 28
    x = X0
    for k in ["ML", "MOB", "BE", "ADM", "DOC", "ALL", "ML+MOB"]:
        c.rect(x, ly - 10, 16, 12, fill=COLORS[k], stroke=COLORS[k], rx=2)
        c.text(x + 22, ly, k, size=12.5)
        x += 22 + tw(k, 12.5) + 24
    c.rect(x + 10, ly - 10, 16, 12, fill=GREY, stroke=GREY, rx=2)
    c.text(x + 32, ly, "Bar penuh = tugas selesai", size=12.5)
    x2 = x + 32 + tw("Bar penuh = tugas selesai", 12.5) + 24
    c.rect(x2, ly - 10, 16, 12, fill="#fff", stroke=GREY, sw=2, rx=2, dash="4 2")
    c.text(x2 + 22, ly, "Bar putus-putus = belum selesai", size=12.5)
    c.text(X0, ly + 28, "Keterangan: jalur ML = Machine Learning, MOB = Mobile Flutter, BE = Backend Laravel, ADM = Admin Blade, DOC = Dokumen/Laporan, ALL = seluruh tim.", size=12, fill=GREY)
    c.text(X0, ly + 48, "Sumber data: docs/project-kit/TASKS.md (status dibaca otomatis saat generasi). Hari 1–28 = kalender relatif proyek 4 minggu.", size=12, fill=GREY)
    c.save(out)
    return c
