"""04 - DFD Level 1."""
from svglib import Canvas, GREY
from dfdlib import Proc, Ent, Store, flow


def build(out):
    W, H = 1880, 1500
    c = Canvas(W, H, "DFD Level 1 — Dekomposisi Sistem Absensi Karyawan (SIAKAR)")
    c.text(W / 2, 60, "Proses 1.0 – 6.0 dan penyimpanan data D1 – D6 (12 tabel basis data); seimbang dengan DFD Level 0", size=13.5, anchor="middle", fill=GREY)

    kar = Ent(c, 105, 640, "Karyawan")
    adm = Ent(c, 1740, 430, "Admin HR")
    ats = Ent(c, 1740, 1080, "Atasan")

    p1 = Proc(c, 1250, 200, 92, "1.0", "Autentikasi &\nDevice Binding")
    p2 = Proc(c, 420, 470, 92, "2.0", "Registrasi\nWajah")
    p3 = Proc(c, 420, 930, 92, "3.0", "Absensi Masuk\n& Pulang")
    p5 = Proc(c, 1420, 470, 92, "5.0", "Manajemen Master\nData & Jadwal")
    p6 = Proc(c, 1420, 830, 92, "6.0", "Monitoring, Koreksi\n& Laporan CSV")
    p4 = Proc(c, 1420, 1190, 92, "4.0", "Pengajuan &\nPersetujuan Izin")

    d1 = Store(c, 930, 330, "D1", "Pengguna &\nToken Akses")
    d2 = Store(c, 760, 600, "D2", "Data Wajah\n(embedding + foto)")
    d6 = Store(c, 760, 830, "D6", "Jadwal, Shift, Lokasi\n& Hari Libur")
    d3 = Store(c, 760, 1070, "D3", "Absensi &\nFoto Bukti")
    d5 = Store(c, 1150, 770, "D5", "Master Karyawan,\nDepartemen, Jabatan")
    d4 = Store(c, 1000, 1340, "D4", "Pengajuan Izin")

    # ---- 1.0 Autentikasi: entitas luar lewat jalur ortogonal
    c.arrow([(90, kar.t), (90, 112), (1182, 112)], head="aF", sw=1.7)
    c.label(450, 112, "kredensial & device_id (Karyawan)", size=12.5)
    c.arrow([(1160, 150), (125, 150), (125, kar.t)], head="aF", sw=1.7)
    c.label(450, 150, "token & profil (Karyawan)", size=12.5)

    c.arrow([(ats.r_, ats.cy - 14), (1840, ats.cy - 14), (1840, 130), (1335, 130)], head="aF", sw=1.7)
    c.label(1620, 130, "kredensial & device_id (Atasan)", size=12.5)
    c.arrow([(1336, 208), (1862, 208), (1862, ats.cy + 14), (ats.r_, ats.cy + 14)], head="aF", sw=1.7)
    c.label(1620, 208, "token & profil (Atasan)", size=12.5)

    flow(c, adm, p1, "kredensial admin (web)", off=-14, side=-1, t=0.66)
    flow(c, p1, adm, "sesi login admin", off=-14, side=-1, t=0.3)
    flow(c, p1, d1, "token &\ndevice_id terikat", off=-14, side=-1, t=0.45)
    flow(c, d1, p1, "data akun\n& peran", off=-14, side=-1, t=0.45)

    # ---- 2.0 Registrasi wajah
    flow(c, kar, p2, "embedding & foto wajah\n(3–5 sampel)", off=-14, side=-1, t=0.45)
    flow(c, p2, kar, "status pendaftaran\nwajah", off=-14, side=-1, t=0.45)
    flow(c, p2, d2, "embedding terenkripsi\n& foto referensi", off=-14, side=-1, t=0.5)
    flow(c, d2, p2, "status wajah\naktif", off=-14, side=-1, t=0.5)

    # ---- 3.0 Absensi
    flow(c, kar, p3, "permintaan absen, embedding,\nGPS, foto bukti", off=-14, side=-1, t=0.45)
    flow(c, p3, kar, "hasil & riwayat\nabsensi", off=-14, side=-1, t=0.45)
    flow(c, d2, p3, "embedding\nterdaftar", off=0, side=1, t=0.45)
    flow(c, d6, p3, "jadwal, hari libur,\nlokasi kantor", off=0, side=-1, t=0.5)
    flow(c, p3, d3, "transaksi absensi\n+ foto bukti", off=-14, side=-1, t=0.5)
    flow(c, d3, p3, "status absensi\nhari ini", off=-14, side=-1, t=0.5)

    # ---- 4.0 Izin
    flow(c, ats, p4, "keputusan\nsetuju / tolak", off=-14, side=-1, t=0.5)
    flow(c, p4, ats, "daftar pengajuan\n& rekap tim", off=-14, side=-1, t=0.5)
    flow(c, p4, d4, "pengajuan &\nkeputusan", off=-14, side=-1, t=0.5)
    flow(c, d4, p4, "data pengajuan", off=-14, side=-1, t=0.5)
    flow(c, p4, d3, "status izin/sakit/cuti\n(saat disetujui)", off=0, side=-1, t=0.45)
    flow(c, d5, p4, "relasi atasan\n& data pemohon", off=0, side=1, t=0.62)

    # ---- 5.0 Master
    flow(c, adm, p5, "data master & jadwal,\nreset wajah / perangkat", off=-14, side=-1, t=0.35, lab_dy=6)
    flow(c, p5, adm, "data master\n& jadwal", off=-14, side=-1, t=0.5)
    flow(c, p5, d5, "data karyawan,\ndepartemen, jabatan", off=0, side=1, t=0.68, lab_dx=28)
    flow(c, p5, d6, "jadwal, shift, lokasi,\nhari libur", off=0, side=-1, t=0.3)
    flow(c, p5, d1, "reset device_id", off=0, side=1, t=0.5)
    flow(c, p5, d2, "hapus data wajah", off=0, side=1, t=0.35)

    # ---- 6.0 Monitoring
    flow(c, adm, p6, "koreksi absensi,\nparameter laporan", off=-14, side=-1, t=0.5)
    flow(c, p6, adm, "monitoring, rekap,\nberkas CSV", off=-14, side=-1, t=0.5)
    flow(c, p6, d3, "koreksi status\n& jam", off=-14, side=-1, t=0.4)
    flow(c, d3, p6, "data absensi", off=-14, side=-1, t=0.4)
    flow(c, d5, p6, "data karyawan\n& departemen", off=0, side=-1, t=0.4)

    # ---- Karyawan <-> 4.0 (jalur ortogonal sisi bawah)
    ya, yb = 1425, 1458
    c.arrow([(90, kar.b), (90, ya), (p4.cx - 22, ya), (p4.cx - 22, p4.cy + 92)], head="aF", sw=1.7)
    c.label(330, ya, "pengajuan izin / cuti / sakit", size=12.5)
    c.arrow([(p4.cx + 22, p4.cy + 92), (p4.cx + 22, yb), (125, yb), (125, kar.b)], head="aF", sw=1.7)
    c.label(330, yb, "status pengajuan izin", size=12.5)

    c.save(out)
    return c
