"""06 - Use Case Diagram Sistem SIAKAR lengkap (standar UML Use Case)."""
import math
from svglib import Canvas, INK, GREY, LINE


def uc(c, cx, cy, lines, rx=135, ry=32, fill="#F4F8FD", size=12.5):
    if isinstance(lines, str):
        lines = lines.split("\n")
    c.ellipse(cx, cy, rx, ry, fill=fill, stroke=LINE, sw=1.7)
    c.mtext(cx, cy, lines, size=size, lh=size * 1.22)
    return (cx, cy, rx, ry)


def ellipse_pt(u, tx, ty):
    cx, cy, rx, ry = u
    dx, dy = tx - cx, ty - cy
    ang = math.atan2(dy / ry, dx / rx)
    return (cx + rx * math.cos(ang), cy + ry * math.sin(ang))


def assoc_side(c, ax, ay, u, side="left"):
    tx = u[0] - u[2] if side == "left" else u[0] + u[2]
    ty = u[1]
    c.line(ax, ay, tx, ty, stroke=LINE, sw=1.5)


def rel_uc(c, u_from, u_to, stereo, dy_lab=0, dx_lab=0, t=0.5):
    p0 = ellipse_pt(u_from, u_to[0], u_to[1])
    p1 = ellipse_pt(u_to, u_from[0], u_from[1])
    c.arrow([p0, p1], head="aO", dash="6 4", sw=1.5)
    mx = p0[0] + (p1[0] - p0[0]) * t + dx_lab
    my = p0[1] + (p1[1] - p0[1]) * t + dy_lab
    c.label(mx, my, stereo, size=11.5, fill="#1F4E8C")


def build(out):
    W, H = 1860, 1280
    c = Canvas(W, H, "Use Case Diagram — Sistem Absensi Karyawan (SIAKAR)")
    c.text(W / 2, 58, "Notasi UML Use Case: Actor, System Boundary, Use Case, Association, Generalization, «include», dan «extend»",
           size=13.5, anchor="middle", fill=GREY)

    # System Boundary
    bx, by, bw, bh = 250, 90, 1360, 1085
    c.rect(bx, by, bw, bh, fill="#FCFEFC", stroke=INK, sw=2.2, rx=8)
    c.rect(bx + 20, by + 12, 420, 32, fill="#E3F3E7", stroke="#7A8F80", sw=1.2, rx=5)
    c.text(bx + 230, by + 33, "Sistem Absensi Karyawan (SIAKAR)", size=15, bold=True, anchor="middle")

    # Sub-area visual halus (Mobile API vs Web Admin)
    c.rect(bx + 22, by + 56, 895, bh - 76, fill="#F8FBF9", stroke="#CFDDD2", sw=1.2, rx=6, dash="6 4")
    c.text(bx + 40, by + 80, "Subsistem Mobile & REST API (/api/v1)", size=12.5, bold=True, fill="#1F6B33")

    c.rect(bx + 935, by + 56, 403, bh - 76, fill="#F9FAFD", stroke="#CFD5E6", sw=1.2, rx=6, dash="6 4")
    c.text(bx + 953, by + 80, "Subsistem Panel Web Admin (/admin)", size=12.5, bold=True, fill=INK)

    # Actors
    kar_x, kar_y = 115, 360
    ats_x, ats_y = 115, 920
    adm_x, adm_y = 1745, 560

    c.stickman(kar_x, kar_y, "Karyawan", size=14, scale=1.0)
    c.stickman(ats_x, ats_y, "Atasan", size=14, scale=1.0)
    c.stickman(adm_x, adm_y, "Admin HR", size=14, scale=1.0)

    # Generalization: Atasan --|> Karyawan (mewarisi seluruh hak akses Karyawan)
    c.arrow([(ats_x, ats_y - 10), (kar_x, kar_y + 112)], head="aT", sw=1.8)
    c.label(115, 655, "Generalization\n(mewarisi Karyawan)", size=11.5, fill=GREY)

    # Kolom 1: Use Case Utama Karyawan & Atasan
    cx1 = 455
    uc_login   = uc(c, cx1, 215, "Login & Logout\nAplikasi Mobile", rx=135, ry=31, fill="#E3F3E7")
    uc_beranda = uc(c, cx1, 310, "Lihat Beranda,\nJadwal & Profil", rx=135, ry=31, fill="#E3F3E7")
    uc_enroll  = uc(c, cx1, 415, "Registrasi Wajah\n(3–5 Foto Oval)", rx=135, ry=31, fill="#E3F3E7")
    uc_in      = uc(c, cx1, 530, "Absen Masuk\n(Check-In)", rx=135, ry=31, fill="#E3F3E7")
    uc_out     = uc(c, cx1, 640, "Absen Pulang\n(Check-Out)", rx=135, ry=31, fill="#E3F3E7")
    uc_hist    = uc(c, cx1, 745, "Lihat Riwayat\nAbsensi Bulanan", rx=135, ry=31, fill="#E3F3E7")
    uc_izin    = uc(c, cx1, 855, "Ajukan Izin /\nSakit / Cuti", rx=135, ry=31, fill="#E3F3E7")

    # Use Case Khusus Atasan
    uc_appr    = uc(c, cx1, 985, "Setujui / Tolak\nPengajuan Izin Bawahan", rx=145, ry=32, fill="#FFF6DC")
    uc_recap   = uc(c, cx1, 1090, "Lihat Rekap\nKehadiran Tim", rx=135, ry=31, fill="#FFF6DC")

    # Kolom 2: Komponen «include» & «extend» Mobile/API
    cx2 = 955
    uc_dev     = uc(c, cx2, 225, "Validasi Pengikatan\nPerangkat (Device Binding)", rx=155, ry=33, fill="#EAF2FB")
    uc_reface  = uc(c, cx2, 355, "Pendaftaran Ulang\nWajah (replace=true)", rx=148, ry=31, fill="#FEF7EC")
    uc_det     = uc(c, cx2, 495, "Deteksi Wajah Oval &\nLiveness L1 (TFLite)", rx=155, ry=33, fill="#EAF2FB")
    uc_match   = uc(c, cx2, 650, "Verifikasi Cosine Similarity\n& Geofencing Haversine", rx=162, ry=34, fill="#EAF2FB")
    uc_lamp    = uc(c, cx2, 855, "Unggah Lampiran\nSurat Bukti Izin/Sakit", rx=150, ry=32, fill="#FEF7EC")
    uc_sync    = uc(c, cx2, 1005, "Catat Otomatis Baris\nAbsensi Izin/Sakit/Cuti", rx=155, ry=33, fill="#EAF2FB")

    # Kolom 3: Use Case Admin HR (Web Blade)
    cx3 = 1385
    uc_alogin  = uc(c, cx3, 230, "Login Panel\nWeb Admin", rx=140, ry=31, fill="#F4F8FD")
    uc_dash    = uc(c, cx3, 350, "Pantau Dasbor KPI &\nTren Kehadiran 14 Hari", rx=152, ry=33, fill="#F4F8FD")
    uc_master  = uc(c, cx3, 480, "Kelola Master Karyawan,\nDepartemen & Jabatan", rx=155, ry=33, fill="#F4F8FD")
    uc_reset   = uc(c, cx3, 610, "Reset Data Wajah &\nReset Perangkat Terikat", rx=155, ry=33, fill="#FEF7EC")
    uc_ops     = uc(c, cx3, 745, "Kelola Shift, Jadwal,\nLokasi Kantor & Hari Libur", rx=160, ry=34, fill="#F4F8FD")
    uc_kor     = uc(c, cx3, 885, "Koreksi Status & Jam\nAbsensi (+ Keterangan)", rx=155, ry=33, fill="#F4F8FD")
    uc_lap     = uc(c, cx3, 1015, "Lihat Rekap Laporan\nKehadiran Periode", rx=150, ry=32, fill="#F4F8FD")
    uc_csv     = uc(c, cx3, 1120, "Ekspor Rekap Laporan\nke Berkas CSV", rx=148, ry=30, fill="#FEF7EC")

    # Associations: Karyawan (sambung langsung ke tepi kiri oval agar tidak memotong oval lain)
    kar_hand = (kar_x + 28, kar_y + 42)
    for target in [uc_login, uc_beranda, uc_enroll, uc_in, uc_out, uc_hist, uc_izin]:
        assoc_side(c, kar_hand[0], kar_hand[1], target, "left")

    # Associations: Atasan
    ats_hand = (ats_x + 28, ats_y + 42)
    for target in [uc_appr, uc_recap]:
        assoc_side(c, ats_hand[0], ats_hand[1], target, "left")

    # Associations: Admin HR (sambung ke tepi kanan oval)
    adm_hand = (adm_x - 28, adm_y + 42)
    for target in [uc_alogin, uc_dash, uc_master, uc_ops, uc_kor, uc_lap]:
        assoc_side(c, adm_hand[0], adm_hand[1], target, "right")

    # Relasi «include» (dari base use case -> sub use case wajib)
    rel_uc(c, uc_login, uc_dev, "«include»", t=0.50, dy_lab=-12)
    rel_uc(c, uc_in, uc_dev, "«include»", t=0.72, dy_lab=-12)
    rel_uc(c, uc_enroll, uc_det, "«include»", t=0.46, dy_lab=14)
    rel_uc(c, uc_in, uc_det, "«include»", t=0.44, dy_lab=-11)
    rel_uc(c, uc_out, uc_det, "«include»", t=0.34, dy_lab=-11)
    rel_uc(c, uc_in, uc_match, "«include»", t=0.72, dy_lab=-11)
    rel_uc(c, uc_out, uc_match, "«include»", t=0.50, dy_lab=14)
    rel_uc(c, uc_appr, uc_sync, "«include»", t=0.50, dy_lab=-12)

    # Relasi «extend» (dari extending use case -> base use case opsional/kondisional)
    rel_uc(c, uc_reface, uc_enroll, "«extend»", t=0.50, dy_lab=-12)
    rel_uc(c, uc_lamp, uc_izin, "«extend»", t=0.50, dy_lab=-12)
    rel_uc(c, uc_reset, uc_master, "«extend»", t=0.50, dx_lab=46)
    rel_uc(c, uc_csv, uc_lap, "«extend»", t=0.50, dx_lab=46)

    # Legenda simbol di bagian bawah
    ly = 1222
    c.rect(250, ly - 24, 1360, 48, fill="#F8FAF8", stroke="#CFDDD2", sw=1.2, rx=6)
    c.line(280, ly, 335, ly, sw=1.6)
    c.text(345, ly + 4, "Association", size=12)
    c.arrow([(455, ly), (515, ly)], head="aT", sw=1.7)
    c.text(525, ly + 4, "Generalization (Pewarisan Aktor)", size=12)
    c.arrow([(765, ly), (830, ly)], head="aO", dash="6 4", sw=1.5)
    c.text(840, ly + 4, "«include» (Sub-proses wajib dijalankan)", size=12)
    c.arrow([(1130, ly), (1195, ly)], head="aO", dash="6 4", sw=1.5)
    c.text(1205, ly + 4, "«extend» (Perluasan opsional / kondisional ke base use case)", size=12)

    c.save(out)
    return c
