"""03 - DFD Level 0 (Diagram Konteks)."""
from svglib import Canvas, GREY
from dfdlib import Proc, Ent, flow


def build(out):
    W, H = 1500, 690
    c = Canvas(W, H, "DFD Level 0 — Diagram Konteks Sistem Absensi Karyawan (SIAKAR)")
    c.text(W / 2, 60, "Notasi Yourdon & DeMarco: proses = lingkaran, entitas luar = persegi panjang, aliran data = panah berlabel", size=13.5, anchor="middle", fill=GREY)
    p0 = Proc(c, 750, 440, 150, "0", "Sistem Absensi\nKaryawan (SIAKAR)", size=16)
    kar = Ent(c, 150, 440, "Karyawan")
    ats = Ent(c, 750, 135, "Atasan")
    adm = Ent(c, 1350, 440, "Admin HR")

    # Karyawan (kiri, horizontal)
    flow(c, kar, p0, "kredensial login & device_id\nembedding + foto wajah (registrasi)\nembedding, GPS, foto bukti (absen)\npengajuan izin / cuti / sakit", off=-14, side=-1, t=0.5)
    flow(c, p0, kar, "token & profil pengguna\nstatus pendaftaran wajah\nhasil & riwayat absensi\nstatus pengajuan izin", off=-14, side=-1, t=0.5)
    # Atasan (atas, vertikal)
    flow(c, ats, p0, "kredensial login & device_id\nkeputusan setuju / tolak izin", off=-24, side=-1, t=0.5)
    flow(c, p0, ats, "token & profil pengguna\ndaftar pengajuan izin tim\nrekap kehadiran tim", off=-24, side=-1, t=0.5)
    # Admin (kanan, horizontal)
    flow(c, adm, p0, "kredensial admin (web)\ndata master & jadwal\nkoreksi absensi + keterangan\nreset wajah / perangkat\nparameter laporan", off=-14, side=-1, t=0.5)
    flow(c, p0, adm, "sesi login admin\ndata master & jadwal\nmonitoring & dasbor operasional\nrekap laporan & berkas CSV", off=-14, side=-1, t=0.5)

    c.text(W / 2, H - 28, "Tidak ada aliran data langsung antar entitas luar; seluruh pertukaran data melewati proses 0 (saldo aliran konsisten dengan DFD Level 1).", size=12.5, anchor="middle", fill=GREY)
    c.save(out)
    return c
