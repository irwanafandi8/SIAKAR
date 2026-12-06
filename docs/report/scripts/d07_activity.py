"""07 - Activity Diagram (Swimlane) untuk 3 alur bisnis utama SIAKAR."""
from svglib import Canvas, Shape, INK, GREEN, GREY, LINE


def start_node(c, cx, cy):
    c.ellipse(cx, cy, 11, 11, fill=INK, stroke=INK, sw=1.5)
    return Shape(cx, cy, 22, 22)


def end_node(c, cx, cy):
    c.ellipse(cx, cy, 14, 14, fill="#fff", stroke=INK, sw=2.0)
    c.ellipse(cx, cy, 8, 8, fill=INK, stroke=INK, sw=1.0)
    return Shape(cx, cy, 28, 28)


def act(c, cx, cy, lines, w=340, h=52, fill="#FFFFFF", size=12.5):
    return c.box(cx, cy, lines, w=w, h=h, size=size, fill=fill, rx=16)


def fork_bar(c, cx, cy, w=220):
    c.rect(cx - w / 2, cy - 3.5, w, 7, fill=INK, stroke=INK, rx=2)
    return Shape(cx, cy, w, 7)


def build(out):
    W, H = 1860, 1680
    c = Canvas(W, H, "Activity Diagram (Swimlane) — Alur Bisnis Utama SIAKAR")
    c.text(W / 2, 58, "Swimlane Lintas Aktor & Subsistem: (I) Registrasi Wajah · (II) Absen Masuk & Pulang · (III) Pengajuan & Persetujuan Izin",
           size=13.5, anchor="middle", fill=GREY)

    # Konfigurasi 3 kolom swimlane
    x0, x1, x2, x3 = 90, 620, 1240, 1820
    cxA = (x0 + x1) / 2     # 355: Karyawan / Atasan
    cxB = (x1 + x2) / 2     # 930: Aplikasi Mobile (Flutter + TFLite)
    cxC = (x2 + x3) / 2     # 1530: Server Laravel / Admin HR

    top_hdr = 84
    hdr_h = 44
    bot_all = 1610

    # Header Swimlane
    headers = [
        (x0, x1 - x0, "Karyawan / Atasan", "#1E1E49"),
        (x1, x2 - x1, "Aplikasi Mobile (Flutter + TFLite On-Device)", "#1F6B33"),
        (x2, x3 - x2, "Server Laravel API (/api/v1) & Web Admin", "#1E1E49"),
    ]
    for lx, lw, title, col in headers:
        c.rect(lx, top_hdr, lw, hdr_h, fill=col, stroke=LINE, sw=1.8)
        c.text(lx + lw / 2, top_hdr + 28, title, size=14.5, bold=True, anchor="middle", fill="#fff")
        c.rect(lx, top_hdr + hdr_h, lw, bot_all - (top_hdr + hdr_h), fill="none", stroke=LINE, sw=1.6)

    # Pita bagian horizontal (I, II, III)
    bands = [
        (128, 535, "I. ALUR REGISTRASI WAJAH", "#F7FBF8"),
        (535, 1135, "II. ALUR ABSEN MASUK & PULANG", "#FDFDF7"),
        (1135, 1610, "III. ALUR PENGAJUAN & PERSETUJUAN IZIN", "#F7FAFD"),
    ]
    for yb0, yb1, btitle, bfill in bands:
        c.rect(x0 + 1, yb0 + 1, x3 - x0 - 2, yb1 - yb0 - 2, fill=bfill, stroke="none", sw=0)
        c.line(x0, yb0, x3, yb0, stroke=LINE, sw=1.8)
        # vertical lane dividers inside band
        c.line(x1, yb0, x1, yb1, stroke="#9AA9A0", sw=1.4, dash="6 4")
        c.line(x2, yb0, x2, yb1, stroke="#9AA9A0", sw=1.4, dash="6 4")
        # Side vertical badge
        c.rect(24, yb0 + 14, 54, yb1 - yb0 - 28, fill="#ECECF4", stroke=LINE, sw=1.3, rx=6)
        mid_y = (yb0 + yb1) / 2
        from xml.sax.saxutils import escape
        c.add(f'<text x="56" y="{mid_y:.1f}" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="700" fill="{INK}" text-anchor="middle" transform="rotate(-90 56 {mid_y:.1f})">{escape(btitle)}</text>')

    # =========================================================================
    # BAGIAN I: REGISTRASI WAJAH (y: 128 .. 535)
    # =========================================================================
    s1 = start_node(c, cxA, 162)
    a1 = act(c, cxA, 224, "Buka menu Registrasi Wajah &\nizinkan akses kamera", w=330, h=48, fill="#fff")
    c.arrow([s1.bot(), a1.top()])

    b1 = act(c, cxB, 224, "Cek GET /face/status & tampilkan\npanduan kamera oval", w=370, h=48, fill="#EAF6EE")
    c.arrow([a1.right(), b1.left()])

    a2 = act(c, cxA, 312, "Posisikan wajah di bingkai oval &\nambil 3–5 sampel foto", w=330, h=50, fill="#fff")
    c.arrow([b1.bot(-90), (cxB - 90, 272), (cxA, 272), a2.top()])

    b2 = act(c, cxB, 312, "Crop oval D-32 → detector.tflite (≥ 0,52)\n→ Liveness L1 → Embedding 128-d", w=390, h=52, fill="#EAF6EE")
    c.arrow([a2.right(), b2.left()])

    d1 = c.decision(cxB, 405, "3–5 sampel\nwajah valid?", w=195, h=74, size=12)
    c.arrow([b2.bot(), d1.top()])
    # Tidak -> kembali ke a2
    c.arrow([d1.left(), (cxA, 405), a2.bot()], head="aF")
    c.label(620, 392, "Tidak (ulangi foto)", size=11.5, fill="#A32121")

    # Ya -> Server enroll
    c1 = act(c, cxC, 312, "POST /api/v1/face/enroll:\nrata-rata & L2-norm 3–5 vektor", w=370, h=50, fill="#FEF7EC")
    c.arrow([d1.right(), (1160, 405), (1160, 312), c1.left()])
    c.label(1090, 392, "Ya", size=11.5, fill=GREEN)

    c2 = act(c, cxC, 405, "Enkripsi Crypt ke tabel data_wajah &\nsimpan foto_referensi di Private Storage", w=390, h=52, fill="#FEF7EC")
    c.arrow([c1.bot(), c2.top()])

    b3 = act(c, cxB, 492, "Terima HTTP 201 & aktifkan tombol\nAbsen Masuk di Beranda", w=370, h=46, fill="#EAF6EE")
    c.arrow([c2.bot(), (cxC, 492), b3.right()])

    e1 = end_node(c, cxA, 492)
    c.arrow([b3.left(), e1.right()])

    # =========================================================================
    # BAGIAN II: ABSEN MASUK & PULANG (y: 535 .. 1135)
    # =========================================================================
    s2 = start_node(c, cxA, 570)
    a3 = act(c, cxA, 632, "Tekan Absen Masuk / Pulang &\nikuti tantangan Liveness L1", w=330, h=50, fill="#fff")
    c.arrow([s2.bot(), a3.top()])

    fk = fork_bar(c, cxB, 590, w=340)
    c.arrow([a3.right(), (660, 632), (660, 565), (cxB, 565), fk.top()])

    b4L = act(c, cxB - 140, 668, "Akuisisi GPS &\ncek isMocked == false", w=245, h=54, fill="#EAF6EE")
    b4R = act(c, cxB + 140, 668, "Detektor ≥ 0,52, Liveness L1\n& Embedding 128-d", w=255, h=54, fill="#EAF6EE")
    c.arrow([(cxB - 140, fk.b), b4L.top()])
    c.arrow([(cxB + 140, fk.b), b4R.top()])

    jn = fork_bar(c, cxB, 738, w=340)
    c.arrow([b4L.bot(), (cxB - 140, jn.t)])
    c.arrow([b4R.bot(), (cxB + 140, jn.t)])

    d2 = c.decision(cxB, 812, "GPS & biometrik\nlokal valid?", w=210, h=76, size=12)
    c.arrow([jn.bot(), d2.top()])

    a_err = act(c, cxA, 895, "Lihat pesan penolakan spesifik\n(Mock GPS / Liveness / Radius / Wajah)", w=360, h=52, fill="#FBE3E3")
    c.arrow([d2.left(), (cxA, 812), a_err.top()])
    c.label(665, 799, "Tidak", size=11.5, fill="#A32121")

    c3 = act(c, cxC, 668, "POST /attendance/check-in | check-out:\ncek X-Device-Id, hari_libur & jadwal", w=400, h=54, fill="#FEF7EC")
    c.arrow([d2.right(), (1185, 812), (1185, 668), c3.left()])
    c.label(1095, 799, "Ya (kirim API)", size=11.5, fill=GREEN)

    c4 = act(c, cxC, 765, "GeofenceService (Haversine ≤ radius) &\nFaceMatchService (Cosine ≥ 0,2167)", w=400, h=54, fill="#FEF7EC")
    c.arrow([c3.bot(), c4.top()])

    d3 = c.decision(cxC, 868, "Seluruh validasi\nserver lolos?", w=215, h=78, size=12)
    c.arrow([c4.bot(), d3.top()])

    # Server tolak -> gabung ke pesan penolakan a_err
    c.arrow([d3.left(), (cxB, 895), a_err.right()])
    c.label(1290, 882, "Tidak (HTTP 403/409/422)", size=11.5, fill="#A32121")

    c5 = act(c, cxC, 990, "Simpan tabel absensi (hadir/terlambat/\npulang) + foto bukti ke Private Storage", w=400, h=54, fill="#FEF7EC")
    c.arrow([d3.bot(), c5.top()])
    c.label(cxC + 32, 928, "Ya", size=11.5, fill=GREEN)

    b5 = act(c, cxB, 1075, "Sinkronkan status Beranda &\ntampilkan ringkasan keberhasilan", w=380, h=50, fill="#EAF6EE")
    c.arrow([c5.bot(), (cxC, 1075), b5.right()])

    e2 = end_node(c, cxA, 1075)
    c.arrow([b5.left(), e2.right()])
    c.arrow([a_err.bot(), (cxA, 1061)], head="aF")

    # =========================================================================
    # BAGIAN III: PENGAJUAN & PERSETUJUAN IZIN (y: 1135 .. 1610)
    # =========================================================================
    s3 = start_node(c, cxA, 1172)
    a4 = act(c, cxA, 1235, "Karyawan isi form izin/sakit/cuti\n& lampiran bukti (opsional)", w=350, h=50, fill="#fff")
    c.arrow([s3.bot(), a4.top()])

    b6 = act(c, cxB, 1235, "Validasi rentang tanggal & kirim\nmultipart POST /api/v1/leaves", w=370, h=50, fill="#EAF6EE")
    c.arrow([a4.right(), b6.left()])

    c6 = act(c, cxC, 1235, "Cek tumpang tindih izin aktif & simpan\npengajuan_izin (status = menunggu)", w=400, h=50, fill="#FEF7EC")
    c.arrow([b6.right(), c6.left()])

    a5 = act(c, cxA, 1345, "Atasan buka menu Persetujuan &\npilih Setujui atau Tolak pengajuan", w=350, h=52, fill="#FFF6DC")
    c.arrow([c6.bot(), (cxC, 1300), (cxA, 1300), a5.top()])

    b7 = act(c, cxB, 1345, "Kirim POST /approvals/{id}/approve\natau /approvals/{id}/reject", w=370, h=52, fill="#EAF6EE")
    c.arrow([a5.right(), b7.left()])

    d4 = c.decision(cxC, 1385, "Keputusan\nAtasan?", w=195, h=76, size=12)
    c.arrow([b7.right(), (1360, 1345), (1360, 1385), d4.left()])

    c7_yes = act(c, cxC - 105, 1500, "Transaksi DB: status = disetujui +\ntulis absensi izin/sakit/cuti", w=275, h=54, fill="#E3F3E7", size=12)
    c7_no  = act(c, cxC + 155, 1500, "Ubah status =\nditolak", w=185, h=54, fill="#FBE3E3", size=12)
    c.arrow([d4.bot(-35), (cxC - 105, 1445), c7_yes.top()])
    c.label(cxC - 105, 1442, "Setujui", size=11.5, fill=GREEN)
    c.arrow([d4.right(), (cxC + 155, 1385), c7_no.top()])
    c.label(cxC + 155, 1435, "Tolak", size=11.5, fill="#A32121")

    b8 = act(c, cxB, 1555, "Perbarui daftar izin & rekap kehadiran\ntim di aplikasi mobile", w=380, h=46, fill="#EAF6EE")
    c.arrow([c7_yes.bot(), (cxC - 105, 1555), b8.right()])
    c.arrow([c7_no.bot(), (cxC + 155, 1572), (cxB, 1572)], head=None, sw=1.5)

    e3 = end_node(c, cxA, 1555)
    c.arrow([b8.left(), e3.right()])

    c.text(W / 2, H - 24, "Simbol UML Activity: lingkaran hitam = Initial Node · persegi membulat = Action · belah ketupat = Decision · balok tebal = Fork/Join · lingkaran ganda = Activity Final.",
           size=12.5, anchor="middle", fill=GREY)
    c.save(out)
    return c
