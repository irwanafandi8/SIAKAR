"""08 - Flowchart Algoritma Verifikasi Biometrik AI, Liveness L1, dan Geofencing."""
from svglib import Canvas, INK, GREEN, GREY, LINE


def build(out):
    W, H = 1820, 1780
    c = Canvas(W, H, "Flowchart — Algoritma Verifikasi Biometrik AI, Liveness L1 & Geofencing")
    c.text(W / 2, 58, "Alur terpadu On-Device TFLite (Mobile Flutter) → Validasi Otoritatif Server (Laravel API /api/v1/attendance/*)",
           size=13.5, anchor="middle", fill=GREY)

    # Pembatas zona eksekusi (Klien vs Server) yang halus
    c.rect(50, 82, 1140, 835, fill="#F9FCF9", stroke="#B8CEC0", sw=1.4, rx=10, dash="8 4")
    c.text(74, 104, "ZONA 1 — EKSEKUSI ON-DEVICE DI PONSEL ANDROID (FLUTTER + TFLITE)", size=12.5, bold=True, fill="#1F6B33")

    c.rect(50, 932, 1140, 785, fill="#FAFBFD", stroke="#BFC8DE", sw=1.4, rx=10, dash="8 4")
    c.text(74, 955, "ZONA 2 — EKSEKUSI OTORITATIF DI SERVER BACKEND (LARAVEL + MYSQL)", size=12.5, bold=True, fill=INK)

    # Kolom kanan: Jalur Penolakan & Legenda Simbol
    cx = 600
    rx_err = 1490

    # --- Langkah 1: Terminator Mulai
    n_start = c.terminator(cx, 138, "Mulai", w=170, h=38, fill="#E3F3E7")

    # --- Langkah 2: Manual Input
    n_man = c.trapezoid(cx, 206, "Pengguna menekan Absen Masuk / Pulang\n& mengikuti instruksi kamera", w=430, h=56, fill="#fff")
    c.arrow([n_start.bot(), n_man.top()])

    # --- Langkah 3: Input-Output (Kamera & GPS)
    n_io = c.para(cx, 294, "Akuisisi stream frame kamera depan\n& posisi GPS (lat, long, isMocked)", w=450, h=54, fill="#fff")
    c.arrow([n_man.bot(), n_io.top()])

    # --- Langkah 4: Processing Praproses D-32
    n_prep = c.box(cx, 384, ["Praproses citra kontrak D-32 (PreprocessService):",
                             "crop oval floor → resize bilinear half_pixel (64×64 & 112×112) → RGB float32 [-1, 1]"],
                   w=610, h=56, size=12.5, fill="#fff")
    c.arrow([n_io.bot(), n_prep.top()])

    # --- Langkah 5: Predefined Process detector.tflite
    n_det = c.predefined(cx, 474, ["Inferensi detector.tflite [1, 64, 64, 3]",
                                   "keluaran: [face_score, cx, cy, w, h]"], w=470, h=54, size=13)
    c.arrow([n_prep.bot(), n_det.top()])

    # --- Langkah 6: Decision Detektor
    d_det = c.decision(cx, 578, "face_score ≥ 0,52 &\nwajah di dalam oval?", w=300, h=86, size=12.5)
    c.arrow([n_det.bot(), d_det.top()])

    # --- Langkah 7: Predefined Process Liveness L1
    n_liv = c.predefined(cx, 684, ["Evaluasi Liveness L1 Challenge-Response",
                                   "(perubahan posisi Δcx, Δcy / skala wajah antar-frame)"], w=490, h=54, size=12.5)
    c.arrow([d_det.bot(), n_liv.top()])
    c.label(cx + 22, 634, "Ya", size=12, fill=GREEN)

    # --- Langkah 8: Decision Liveness & Mock GPS
    d_liv = c.decision(cx, 788, "Liveness L1 lolos &\nisMocked == false?", w=300, h=86, size=12.5)
    c.arrow([n_liv.bot(), d_liv.top()])

    # --- Langkah 9: Predefined Process Embedding 128-d (sisi kiri bawah Zona 1 -> lanjut ke Server)
    n_emb = c.predefined(cx, 876, ["Inferensi siakar_embedding.tflite [1, 112, 112, 3] → vektor 128-d L2-norm",
                                   "& kirim HTTPS POST /api/v1/attendance/* (+ X-Device-Id)"], w=600, h=52, size=12.5)
    c.arrow([d_liv.bot(), n_emb.top()])
    c.label(cx + 22, 840, "Ya", size=12, fill=GREEN)

    # --- Langkah 10 (Server): Baca Master & Data Wajah dari Disk Storage MySQL
    db_read = c.cylinder(175, 1028, ["MySQL siakar", "pengguna, data_wajah,", "jadwal, lokasi, libur"], w=205, h=96, size=12, fill="#F4F4FA")
    d_srv = c.decision(cx, 1028, "Device cocok, wajah aktif,\nbukan libur & ada jadwal?", w=330, h=92, size=12.5)
    c.arrow([n_emb.bot(), d_srv.top()])
    c.arrow([db_read.right(), d_srv.left()], head="aF", dash="5 3")
    c.label(335, 1012, "baca data", size=11.5, fill=GREY)

    # --- Langkah 11: Predefined Process Geofencing Haversine
    n_geo = c.predefined(cx, 1142, ["GeofenceService: hitung jarak Haversine d (meter)",
                                   "terhadap seluruh titik lokasi_kantor"], w=490, h=54, size=12.5)
    c.arrow([d_srv.bot(), n_geo.top()])
    c.label(cx + 22, 1088, "Ya", size=12, fill=GREEN)

    # --- Langkah 12: Decision Geofence
    d_geo = c.decision(cx, 1244, "Jarak terdekat\nd ≤ radius_meter?", w=290, h=84, size=12.5)
    c.arrow([n_geo.bot(), d_geo.top()])

    # --- Langkah 13: Predefined Process Cosine Similarity
    n_cos = c.predefined(cx, 1350, ["FaceMatchService: dekripsi embedding referensi",
                                   "& hitung Cosine Similarity s = u · v"], w=490, h=54, size=12.5)
    c.arrow([d_geo.bot(), n_cos.top()])
    c.label(cx + 22, 1299, "Ya", size=12, fill=GREEN)

    # --- Langkah 14: Decision Threshold 0,2167
    d_cos = c.decision(cx, 1454, "Skor kemiripan\ns ≥ 0,2167?", w=280, h=84, size=12.5)
    c.arrow([n_cos.bot(), d_cos.top()])

    # --- Langkah 15: Processing Penentuan Status + Disk Storage Simpan DB & Foto
    n_stat = c.box(cx, 1554, ["Tentukan status server (jam_masuk ≤ shift + toleransi → hadir, selain itu terlambat)",
                              "& catat waktu otoritatif Asia/Jakarta"], w=590, h=50, size=12.5, fill="#fff")
    c.arrow([d_cos.bot(), n_stat.top()])
    c.label(cx + 22, 1509, "Ya", size=12, fill=GREEN)

    db_save = c.cylinder(175, 1642, ["MySQL absensi &", "Private Storage", "(foto bukti)"], w=205, h=92, size=12, fill="#E3F3E7")
    n_disp_ok = c.display(cx, 1642, ["Tampilkan status Berhasil (Hadir / Terlambat / Pulang),",
                                     "jam tercatat & skor kemiripan wajah"], w=500, h=54, size=12.5, fill="#E3F3E7")
    c.arrow([n_stat.bot(), n_disp_ok.top()])
    c.arrow([n_stat.left(), (175, 1554), db_save.top()])
    c.label(250, 1540, "simpan transaksi", size=11.5, fill=GREEN)

    # --- Langkah 16: Terminator Selesai
    n_end = c.terminator(cx, 1734, "Selesai", w=180, h=40, fill="#E3F3E7")
    c.arrow([n_disp_ok.bot(), n_end.top()])

    # =========================================================================
    # JALUR PENOLAKAN (KANAN) -> DISPLAY ERROR -> SELESAI
    # =========================================================================
    rail_x = 1245
    c.line(rail_x, 578, rail_x, 1454, stroke="#A32121", sw=1.8)

    rejects = [
        (d_det, "Tidak (FACE_NOT_IN_OVAL)"),
        (d_liv, "Tidak (LIVENESS / MOCK_GPS)"),
        (d_srv, "Tidak (403 / 409 / HOLIDAY / NO_SCHEDULE)"),
        (d_geo, "Tidak (422 OUT_OF_RADIUS + jarak)"),
        (d_cos, "Tidak (422 FACE_MISMATCH + skor)"),
    ]
    for dec, msg in rejects:
        c.line(dec.r, dec.cy, rail_x, dec.cy, stroke="#A32121", sw=1.7)
        c.label(965, dec.cy - 13, msg, size=11.5, fill="#A32121")

    disp_err = c.display(rx_err, 1454, ["Tampilkan pesan penolakan",
                                        "Bahasa Indonesia sesuai kode",
                                        "kesalahan ke layar pengguna"], w=360, h=74, size=12.5, fill="#FBE3E3")
    c.arrow([(rail_x, 1454), disp_err.left()], stroke="#A32121")
    c.arrow([disp_err.bot(), (rx_err, 1734), n_end.right()], stroke=LINE)

    # =========================================================================
    # KOTAK LEGENDA SIMBOL FLOWCHART STANDAR (KANAN ATAS, DI ATAS REL PENOLAKAN)
    # =========================================================================
    lx, ly, lw, lh = 1235, 82, 535, 458
    c.rect(lx, ly, lw, lh, fill="#FFFFFF", stroke=LINE, sw=1.6, rx=8)
    c.rect(lx, ly, lw, 34, fill=INK, stroke=LINE, sw=1.6, rx=8)
    c.text(lx + lw / 2, ly + 23, "Legenda Simbol Standar Flowchart", size=13.5, bold=True, anchor="middle", fill="#fff")

    sx = lx + 102
    tx = lx + 210
    c.terminator(sx, ly + 62, "Mulai/Selesai", w=132, h=28, size=10.5)
    c.text(tx, ly + 67, "Terminator (awal / akhir algoritma)", size=12)

    c.trapezoid(sx, ly + 110, "Input Manual", w=132, h=32, size=10.5)
    c.text(tx, ly + 115, "Manual Input (aksi langsung pengguna)", size=12)

    c.para(sx, ly + 158, "Input / Output", w=142, h=30, sk=11, size=10.5)
    c.text(tx, ly + 163, "Input-Output (kamera & sensor GPS)", size=12)

    c.box(sx, ly + 206, "Proses", w=132, h=30, size=10.5)
    c.text(tx, ly + 211, "Processing (pengolahan komputasi)", size=12)

    c.predefined(sx, ly + 256, "Sub-proses", w=136, h=32, size=10.5)
    c.text(tx, ly + 261, "Predefined Process (modul TFLite / Service)", size=12)

    c.decision(sx, ly + 314, "Kondisi?", w=130, h=46, size=10.5)
    c.text(tx, ly + 319, "Decision (percabangan logika Ya / Tidak)", size=12)

    c.cylinder(sx, ly + 378, "DB / Disk", w=112, h=46, size=10.5, fill="#F4F4FA")
    c.text(tx, ly + 383, "Disk / Online Storage (MySQL & Storage)", size=12)

    c.display(sx, ly + 432, "Layar UI", w=132, h=32, size=10.5)
    c.text(tx, ly + 437, "Display (tampilan informasi ke layar)", size=12)

    c.save(out)
    return c
