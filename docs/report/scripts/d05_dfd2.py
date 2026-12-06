"""05 - DFD Level 2: dekomposisi proses 3.0 Absensi Masuk & Pulang."""
from svglib import Canvas, GREY
from dfdlib import Proc, Ent, Store, flow


def build(out):
    W, H = 1860, 1200
    c = Canvas(W, H, "DFD Level 2 — Dekomposisi Proses 3.0 Absensi Masuk & Pulang")
    c.text(W / 2, 60, "Sub-proses 3.1 – 3.5 menggunakan penyimpanan D2, D3, D6 dan entitas Karyawan yang sama dengan DFD Level 1", size=13.5, anchor="middle", fill=GREY)

    kar = Ent(c, 110, 620, "Karyawan")
    p31 = Proc(c, 470, 300, 100, "3.1", "Validasi Jadwal\n& Hari Libur")
    p32 = Proc(c, 470, 620, 100, "3.2", "Deteksi Wajah\n& Liveness L1")
    p33 = Proc(c, 940, 620, 100, "3.3", "Ekstraksi &\nPencocokan Embedding")
    p34 = Proc(c, 1230, 300, 100, "3.4", "Validasi Mock GPS &\nGeofencing Haversine")
    p35 = Proc(c, 1375, 620, 100, "3.5", "Pencatatan Transaksi\nAbsensi & Foto Privat")
    d6 = Store(c, 850, 300, "D6", "Jadwal, Shift, Lokasi\n& Hari Libur")
    d2 = Store(c, 1130, 920, "D2", "Data Wajah\n(embedding)")
    d3 = Store(c, 1750, 620, "D3", "Absensi &\nFoto Bukti")

    # --- Karyawan <-> 3.1
    flow(c, kar, p31, "permintaan absen\n(masuk / pulang)", off=-14, side=-1, t=0.5)
    flow(c, p31, kar, "penolakan: NO_SCHEDULE,\nHOLIDAY, ALREADY_CHECKED", off=-14, side=-1, t=0.5)
    flow(c, d6, p31, "jadwal &\nhari libur", off=0, side=-1, t=0.5)
    # D3 -> 3.1 : jalur atas
    c.arrow([(d3.cx, d3.t), (d3.cx, 160), (p31.cx, 160), (p31.cx, p31.t)], head="aF", sw=1.7)
    c.label(1000, 160, "status absensi hari ini (cek ALREADY_CHECKED_IN / OUT)", size=12.5)
    # --- 3.1 -> 3.2
    flow(c, p31, p32, "jadwal valid,\nlanjut verifikasi", off=0, side=-1, t=0.5)
    # --- Karyawan <-> 3.2
    flow(c, kar, p32, "frame kamera &\ngerakan liveness", off=-14, side=-1, t=0.5)
    flow(c, p32, kar, "penolakan: wajah tidak\nvalid / LIVENESS_FAILED", off=-14, side=-1, t=0.5)
    # --- 3.2 -> 3.3
    flow(c, p32, p33, "crop oval 112×112 valid,\nliveness lolos, foto bukti", off=0, side=-1, t=0.5)
    flow(c, d2, p33, "embedding\nterdaftar", off=0, side=1, t=0.5)
    # --- 3.3 -> 3.4
    flow(c, p33, p34, "embedding probe, foto bukti,\nskor kemiripan ≥ 0,2167", off=0, side=-1, t=0.5)
    # --- Karyawan <-> 3.4 (jalur atas)
    c.arrow([(95, kar.t), (95, 100), (1195, 100), (1195, 207)], head="aF", sw=1.7)
    c.label(640, 100, "koordinat GPS + flag Mock GPS", size=12.5)
    c.arrow([(1265, 207), (1265, 125), (125, 125), (125, kar.t)], head="aF", sw=1.7)
    c.label(640, 125, "penolakan: MOCK_LOCATION_DETECTED / OUT_OF_RADIUS", size=12.5)
    flow(c, d6, p34, "lokasi kantor\n(lat, long, radius)", off=0, side=-1, t=0.5)
    # --- 3.4 -> 3.5
    flow(c, p34, p35, "lokasi valid (jarak ≤ radius),\nskor, foto bukti", off=0, side=1, t=0.5)
    # --- 3.5 -> D3 & Karyawan
    flow(c, p35, d3, "transaksi absensi:\nstatus, jam, koordinat,\nskor + foto privat", off=0, side=-1, t=0.5)
    # penolakan skor di 3.3 -> Karyawan (jalur bawah)
    c.arrow([(p33.cx - 30, p33.b), (p33.cx - 30, 1010), (95, 1010), (95, kar.b)], head="aF", sw=1.7)
    c.label(520, 1010, "penolakan FACE_MISMATCH / FACE_NOT_ENROLLED", size=12.5)
    c.arrow([(p35.cx, p35.b), (p35.cx, 1080), (130, 1080), (130, kar.b)], head="aF", sw=1.7)
    c.label(520, 1080, "hasil absensi: status (hadir / terlambat / pulang), jam, skor kemiripan", size=12.5)

    c.save(out)
    return c
