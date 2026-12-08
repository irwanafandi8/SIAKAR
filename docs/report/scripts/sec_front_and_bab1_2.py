"""Bagian Awal (Sampul s.d. Daftar Lampiran), Bab I Pendahuluan, dan Bab II Landasan Teori."""
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
from docx_engine import (
    BLACK,
    MUTED_HEX,
    MUTED_RGB,
    PLACEHOLDER_FILL,
    set_east_asia_font,
)


def _centered_line(doc, text, size=12, bold=False, space_before=0, space_after=4, line_spacing=1.35):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.bold = bold
    r.font.color.rgb = BLACK
    set_east_asia_font(r._r.get_or_add_rPr(), "Times New Roman")
    return p


def build_front_matter(rb):
    doc = rb.doc

    # =========================================================================
    # SECTION 1: HALAMAN SAMPUL (COVER) — halaman i, nomor disembunyikan
    # =========================================================================
    _centered_line(doc, "LAPORAN AKHIR PROYEK PERANGKAT LUNAK", size=14, bold=True, space_before=0, space_after=3)
    _centered_line(doc, "MATA KULIAH MANAJEMEN PROYEK PERANGKAT LUNAK", size=13, bold=True, space_after=12)

    _centered_line(
        doc,
        "PENGEMBANGAN SISTEM ABSENSI KARYAWAN BERBASIS MOBILE\n"
        "DENGAN PENGENALAN WAJAH DARI NOL DAN GEOFENCING\n"
        "(SIAKAR)",
        size=14.5,
        bold=True,
        space_before=4,
        space_after=14,
        line_spacing=1.3,
    )

    # Kotak Placeholder Logo Kampus (5,2 cm rata tengah, proporsional 1 halaman)
    logo_tbl = doc.add_table(rows=1, cols=1)
    logo_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    logo_tbl.autofit = False
    lcell = logo_tbl.rows[0].cells[0]
    lcell.width = Cm(5.2)
    rb._set_cell_shading(lcell, PLACEHOLDER_FILL)
    rb._set_cell_margins(lcell, top=220, bottom=220, left=120, right=120)
    rb._set_cell_borders(
        lcell,
        top=("dashed", "10", MUTED_HEX),
        bottom=("dashed", "10", MUTED_HEX),
        left=("dashed", "10", MUTED_HEX),
        right=("dashed", "10", MUTED_HEX),
    )
    lp = lcell.paragraphs[0]
    lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    lp.paragraph_format.first_line_indent = Cm(0)
    lp.paragraph_format.line_spacing = 1.2
    lp.paragraph_format.space_after = Pt(0)
    rb.add_rich_runs(
        lp,
        "**[ PLACEHOLDER LOGO INSTITUSI ]**\nTempelkan Logo Resmi\nPoliteknik Negeri Indramayu\n(Ukuran ± 4,5 × 4,5 cm)",
        size=9.8,
        color=MUTED_RGB,
    )

    _centered_line(doc, "Disusun untuk Memenuhi Tugas Akhir Lintas Mata Kuliah:", size=11.5, space_before=12, space_after=2)
    _centered_line(doc, "Manajemen Proyek Perangkat Lunak · Pemrograman Mobile 2 · Kecerdasan Buatan", size=11.5, bold=True, space_after=12)

    _centered_line(doc, "Disusun Oleh:", size=12, bold=True, space_after=3)
    _centered_line(doc, "Kelompok 9 — Kelas D4RPL.2C", size=12, bold=True, space_after=6)

    # Tabel 4 anggota Kelompok 9 — D4RPL.2C Politeknik Negeri Indramayu
    mem_tbl = doc.add_table(rows=4, cols=2)
    mem_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    mem_tbl.autofit = False
    members = [
        ("1. Ahmad Yusuf", "NIM: 2305058"),
        ("2. Irwan Afandi", "NIM: 2305066"),
        ("3. Nurmala Rahmawati", "NIM: 2305077"),
        ("4. Tiara Sifani", "NIM: 2305083"),
    ]
    for idx, (m_nama, m_nim) in enumerate(members):
        c0, c1 = mem_tbl.rows[idx].cells[0], mem_tbl.rows[idx].cells[1]
        c0.width = Cm(6.2)
        c1.width = Cm(4.2)
        for c, txt in [(c0, m_nama), (c1, m_nim)]:
            rb._set_cell_margins(c, top=20, bottom=20, left=60, right=60)
            rb._set_cell_borders(c, top=("none", "0", "auto"), bottom=("none", "0", "auto"), left=("none", "0", "auto"), right=("none", "0", "auto"))
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.1
            p.paragraph_format.space_after = Pt(1)
            rb.add_rich_runs(p, txt, size=11.5)

    _centered_line(doc, "Dosen Pengampu: [Isi Nama Dosen Pengampu]", size=12, bold=True, space_before=12, space_after=14)

    _centered_line(doc, "PROGRAM STUDI SARJANA TERAPAN REKAYASA PERANGKAT LUNAK", size=12, bold=True, space_after=2)
    _centered_line(doc, "JURUSAN TEKNIK INFORMATIKA", size=12, bold=True, space_after=2)
    _centered_line(doc, "POLITEKNIK NEGERI INDRAMAYU", size=12, bold=True, space_after=2)
    _centered_line(doc, "2026", size=12, bold=True, space_after=0)

    # =========================================================================
    # SECTION 2: BAGIAN AWAL (Romawi kecil ii, iii, iv... di tengah bawah)
    # =========================================================================
    rb.start_front_matter_section()

    # --- 1. LEMBAR PENGESAHAN (ii)
    rb.front_heading("LEMBAR PENGESAHAN", page_break_before=False)
    rb.para(
        "Laporan Akhir Proyek Perangkat Lunak berjudul **\"Pengembangan Sistem Absensi Karyawan Berbasis "
        "*Mobile* dengan Pengenalan Wajah dari Nol dan *Geofencing* (SIAKAR)\"** yang disusun oleh Kelompok 9 "
        "Kelas D4RPL.2C Politeknik Negeri Indramayu ini telah diperiksa, diuji melalui rangkaian skenario "
        "*User Acceptance Testing* (UAT), serta disetujui untuk memenuhi syarat kelulusan proyek akhir pada "
        "Mata Kuliah Manajemen Proyek Perangkat Lunak.",
        indent=True,
    )

    info_rows = [
        ["Judul Proyek", ": Sistem Absensi Karyawan Berbasis *Mobile* dengan *Face Recognition* (SIAKAR)"],
        ["Kelompok / Kelas", ": Kelompok 9 / D4RPL.2C — Politeknik Negeri Indramayu"],
        ["Anggota Tim Pelaksana", ": 1. Ahmad Yusuf (2305058)   ·   2. Irwan Afandi (2305066)\n  3. Nurmala Rahmawati (2305077)   ·   4. Tiara Sifani (2305083)"],
        ["Repositori Kode Sumber", ": `https://github.com/irwanafandi8/SIAKAR`"],
    ]
    itbl = doc.add_table(rows=len(info_rows), cols=2)
    itbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    itbl.autofit = False
    for i, (k, v) in enumerate(info_rows):
        c0, c1 = itbl.rows[i].cells[0], itbl.rows[i].cells[1]
        c0.width, c1.width = Cm(4.4), Cm(9.6)
        for c, txt in [(c0, k), (c1, v)]:
            rb._set_cell_margins(c, top=25, bottom=25, left=40, right=40)
            rb._set_cell_borders(c, top=("none", "0", "auto"), bottom=("none", "0", "auto"), left=("none", "0", "auto"), right=("none", "0", "auto"))
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(1)
            rb.add_rich_runs(p, txt, size=11)

    _centered_line(doc, "Indramayu, Desember 2026", size=11.5, space_before=10, space_after=4)
    _centered_line(doc, "Menyetujui dan Mengesahkan,", size=11.5, bold=True, space_after=6)

    sig_tbl = doc.add_table(rows=2, cols=2)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig_tbl.autofit = False
    sig_headers = [
        ("Dosen Pengampu\nManajemen Proyek Perangkat Lunak,", "Perwakilan Kelompok 9\nTim Pengembang SIAKAR,"),
        ("\n\n**[Isi Nama Dosen Pengampu]**\nNIP/NIDN: [Isi NIP/NIDN]", "\n\n**[Isi Nama Ketua Kelompok 9]**\nNIM: [Isi NIM Ketua]"),
    ]
    for r_i, pair in enumerate(sig_headers):
        for c_i, txt in enumerate(pair):
            cell = sig_tbl.rows[r_i].cells[c_i]
            cell.width = Cm(7.0)
            rb._set_cell_margins(cell, top=30, bottom=30, left=60, right=60)
            rb._set_cell_borders(cell, top=("none", "0", "auto"), bottom=("none", "0", "auto"), left=("none", "0", "auto"), right=("none", "0", "auto"))
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.2
            p.paragraph_format.space_after = Pt(0)
            rb.add_rich_runs(p, txt, size=11)

    _centered_line(
        doc,
        "Mengetahui,\nKoordinator Program Studi D4 Rekayasa Perangkat Lunak\n\n\n[Isi Nama Koordinator Prodi]\nNIP/NIDN: [Isi NIP/NIDN]",
        size=11,
        space_before=6,
        space_after=0,
        line_spacing=1.2,
    )

    # --- 2. KATA PENGANTAR (iii)
    rb.front_heading("KATA PENGANTAR", page_break_before=True)
    rb.para(
        "Puji dan syukur dipanjatkan ke hadirat Tuhan Yang Maha Esa karena atas rahmat dan karunia-Nya, "
        "tim penyusun dapat menyelesaikan pengembangan purwarupa sekaligus penyusunan Laporan Akhir Proyek "
        "berjudul **\"Sistem Absensi Karyawan Berbasis *Mobile* dengan Pengenalan Wajah dari Nol dan "
        "*Geofencing* (SIAKAR)\"** tepat pada waktunya. Laporan ini disusun sebagai dokumentasi rekayasa dan "
        "pertanggungjawaban manajerial pada Mata Kuliah Manajemen Proyek Perangkat Lunak yang terintegrasi "
        "dengan Mata Kuliah Pemrograman *Mobile* 2 dan Kecerdasan Buatan di Program Studi Sarjana Terapan "
        "Rekayasa Perangkat Lunak, Politeknik Negeri Indramayu.",
    )
    rb.para(
        "Proyek SIAKAR dirancang untuk menjawab permasalahan klasik pencatatan kehadiran organisasi, mulai "
        "dari potensi penitipan absen (*buddy punching*), ketidakterlacakan lokasi fisik saat presensi, "
        "lambatnya rekapitulasi manual oleh bagian Sumber Daya Manusia (SDM), hingga tuntutan pelindungan "
        "data biometrik. Seluruh komponen perangkat lunak dibangun secara terpadu dalam satu *monorepo* yang "
        "mencakup aplikasi *mobile* Android berbasis Flutter (*Clean Architecture* + Cubit), *backend* REST API "
        "dan panel web administrasi berbasis Laravel + Blade + MySQL, serta *pipeline* pelatihan model "
        "kecerdasan buatan *Convolutional Neural Network* (CNN) yang dilatih murni dari nol (*from scratch*) "
        "menggunakan dataset wajah sintetis DigiFace-1M.",
    )
    rb.para(
        "Penyusunan laporan dan penyelesaian sistem ini tidak terlepas dari bimbingan, arahan metodologis, "
        "serta dukungan berbagai pihak. Oleh karena itu, tim penyusun menyampaikan apresiasi dan terima kasih "
        "kepada Dosen Pengampu Mata Kuliah Manajemen Proyek Perangkat Lunak, Pemrograman *Mobile* 2, dan "
        "Kecerdasan Buatan atas seluruh masukan arsitektural dan evaluasi kritis selama empat minggu siklus "
        "pengerjaan proyek, serta kepada seluruh rekan Kelas D4RPL.2C yang telah berpartisipasi dalam sesi "
        "pengujian fungsional sistem.",
    )
    rb.para(
        "Tim penyusun menyadari bahwa purwarupa SIAKAR masih memiliki sejumlah keterbatasan teknis, khususnya "
        "terkait selisih distribusi citra sintetis terhadap kamera perangkat nyata (*synthetic-to-real domain gap*). "
        "Kritik dan saran konstruktif sangat diharapkan guna penyempurnaan sistem pada pengembangan berikutnya. "
        "Semoga laporan akhir ini memberikan manfaat akademik dan praktis bagi pembaca.",
    )
    rb.para("Indramayu, Desember 2026\n\nTim Penyusun (Kelompok 9)", indent=False, align=WD_ALIGN_PARAGRAPH.RIGHT, spacing=1.2)

    # --- 3. ABSTRAK (iv, spasi 1,0)
    rb.front_heading("ABSTRAK", page_break_before=True)
    rb.para(
        "**PENGEMBANGAN SISTEM ABSENSI KARYAWAN BERBASIS *MOBILE* DENGAN PENGENALAN WAJAH DARI NOL DAN "
        "*GEOFENCING* (SIAKAR)**",
        indent=False,
        spacing=1.0,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=8,
    )
    rb.para(
        "Pencatatan kehadiran karyawan yang masih mengandalkan daftar hadir konvensional maupun validasi "
        "lokasi tunggal rentan terhadap kecurangan penitipan absen, pemalsuan titik koordinat, keterlambatan "
        "rekapitulasi periodik, serta risiko kebocoran privasi biometrik apabila citra wajah mentah diproses "
        "secara terbuka. Proyek SIAKAR (*Sistem Absensi Karyawan*) bertujuan merancang, mengelola, dan "
        "mengimplementasikan sistem informasi presensi terintegrasi berbasis *mobile* Android dan web "
        "administrasi yang menggabungkan verifikasi biometrik wajah *on-device* dengan validasi radius lokasi "
        "kantor (*geofencing*) secara otoritatif di sisi peladen (*server*). Pelaksanaan proyek dikelola selama "
        "empat minggu menggunakan struktur rincian kerja (*Work Breakdown Structure*) `T-101` hingga `T-408` "
        "dalam arsitektur *monorepo* yang terdiri atas aplikasi Flutter (*Clean Architecture* dan *state management* "
        "Cubit), layanan *backend* Laravel REST API (`/api/v1`) berautentikasi Sanctum dengan pengikatan perangkat "
        "(`X-Device-Id`) serta panel web Blade berbasis MySQL (12 tabel), dan *pipeline* pelatihan *Machine Learning* "
        "Python lokal. Mematuhi batasan akademik tanpa bobot pralatih (*no pretrained weights*) dan larangan "
        "penyimpanan dataset wajah manusia nyata, model detektor area oval (`detector.tflite`, masukan `64×64`, "
        "ukuran `1,13 MB`) serta model ekstraksi *embedding* CNN berdimensi 128 dengan kepala margin *CosFace* "
        "(`siakar_embedding.tflite`, masukan `112×112`, ukuran `4,57 MB`) dilatih sepenuhnya dari nol di atas "
        "72.000 citra sintetis DigiFace-1M (1.000 identitas) dengan kontrak praproses numerik tunggal `D-32` "
        "lintas Python dan Dart. Hasil evaluasi pada himpunan uji terbuka (Kelompok C, 2.000 pasangan identitas "
        "baru) menunjukkan model CNN *CosFace* mencapai *Equal Error Rate* (EER) sebesar `0,1080`, ROC AUC sebesar "
        "`0,9588`, dan akurasi klasifikasi Top-1 sebesar `80,94%` pada ambang validasi `0,2167`, melampaui secara "
        "signifikan *baseline* klasik HOG (EER `0,4210`), LBP (EER `0,4710`), dan gabungan HOG+LBP (EER `0,4350`), "
        "sementara detektor wajah mencapai skor F1 uji `0,9950` dan ROC AUC `0,9999` pada ambang `0,52`. Seluruh "
        "subsistem lolos verifikasi otomatis tanpa regresi melalui 50 pengujian PHPUnit (847 *assertions*), "
        "44 pengujian unit/paritas Flutter (`0` temuan analisis statis), dan 22 pengujian Pytest, serta lulus "
        "8 skenario *User Acceptance Testing* (UAT) pada perangkat fisik Android.",
        indent=False,
        spacing=1.0,
        space_after=8,
    )
    rb.para(
        "**Kata Kunci:** *Sistem Absensi Karyawan*, *Face Recognition from Scratch*, *CosFace Embedding*, "
        "*TensorFlow Lite On-Device*, *Geofencing Haversine*, *Clean Architecture Flutter*, *Manajemen Proyek Perangkat Lunak*.",
        indent=False,
        spacing=1.0,
        space_after=4,
    )

    # --- 4. DAFTAR ISI (langsung terisi hyperlink + PAGEREF tanpa teks instruksi manual)
    rb.front_heading("DAFTAR ISI", page_break_before=True)
    rb.place_toc_anchor()

    # --- 5. DAFTAR TABEL (langsung terisi hyperlink + PAGEREF)
    rb.front_heading("DAFTAR TABEL", page_break_before=True)
    rb.place_lot_anchor()

    # --- 6. DAFTAR GAMBAR (langsung terisi hyperlink + PAGEREF)
    rb.front_heading("DAFTAR GAMBAR", page_break_before=True)
    rb.place_lof_anchor()

    # --- 7. DAFTAR LAMPIRAN
    rb.front_heading("DAFTAR LAMPIRAN", page_break_before=True)
    rb.para(
        "Daftar lampiran pendukung yang disertakan pada bagian akhir laporan akhir proyek SIAKAR ini adalah "
        "sebagai berikut:",
        indent=False,
    )
    rb.numbered_list([
        "**Lampiran A — Tautan Repositori GitHub dan Struktur Direktori *Monorepo* SIAKAR**",
        "**Lampiran B — Akun *Seeder* Demo dan Perintah Menjalankan Sistem**",
        "**Lampiran C — Dokumentasi Keluaran Terminal Pengujian Otomatis (*Test Suite*)**",
    ])


def build_bab_1(rb):
    rb.chapter("BAB I", "PENDAHULUAN", restart_page_one=True)

    rb.h2("1.1 Latar Belakang")
    rb.para(
        "Transformasi digital pada fungsi pengelolaan Sumber Daya Manusia (SDM) menuntut tersedianya mekanisme "
        "pencatatan kehadiran karyawan yang akurat, tertelusur secara waktu nyata (*real-time*), serta tahan "
        "terhadap manipulasi identitas maupun lokasi. Sistem presensi konvensional berbasis buku tanda tangan "
        "maupun kartu magnetik terbukti rentan terhadap praktik penitipan absen (*buddy punching*) dan membebani "
        "staf administrasi HRD dengan proses rekapitulasi bulanan yang lambat serta rawan kesalahan salin. Di "
        "sisi lain, perangkat pemindai sidik jari atau terminal wajah stasioner di pintu gedung tidak memadai "
        "ketika organisasi memiliki beberapa kantor cabang atau menerapkan pembagian jadwal *shift* dinamis.",
    )
    rb.para(
        "Aplikasi presensi berbasis perangkat bergerak (*mobile attendance*) menawarkan fleksibilitas tinggi "
        "dengan memanfaatkan sensor kamera depan dan penerima sinyal *Global Positioning System* (GPS) yang "
        "telah tersedia pada ponsel pintar karyawan. Namun demikian, implementasi sistem presensi *mobile* "
        "menghadapi lima tantangan rekayasa krusial sebagaimana diidentifikasi pada tahap analisis proyek SIAKAR, "
        "yaitu: (1) pencegahan penitipan absen antar-rekan kerja melalui verifikasi biometrik yang terikat pada "
        "perangkat milik pengguna, (2) penegakan kehadiran di dalam batas geografis kantor yang sah melalui "
        "*geofencing* serta penolakan koordinat palsu (*Mock GPS*), (3) otomatisasi perhitungan status hadir dan "
        "keterlambatan lintas *shift* beserta ekspor laporan terstruktur, (4) digitalisasi alur pengajuan dan "
        "persetujuan izin, sakit, maupun cuti secara berjenjang oleh atasan langsung, serta (5) pelindungan "
        "privasi data biometrik wajah yang tergolong data pribadi spesifik.",
    )
    rb.para(
        "Dari sudut pandang Manajemen Proyek Perangkat Lunak (MPPL), pengembangan SIAKAR memiliki tingkat "
        "kompleksitas tinggi karena mengintegrasikan tiga disiplin rekayasa sekaligus—rekayasa aplikasi *mobile* "
        "Flutter, rekayasa *backend* dan web administrasi Laravel, serta rekayasa *pipeline* kecerdasan buatan "
        "pengenalan wajah—di bawah batasan waktu pengerjaan efektif empat minggu dan aturan akademik yang ketat. "
        "Seluruh model kecerdasan buatan pada proyek ini diwajibkan dibangun dan dilatih murni dari nol (*from "
        "scratch*) tanpa menggunakan bobot pralatih (*pretrained weights*) pihak ketiga seperti ML Kit, FaceNet, "
        "ArcFace, maupun MobileNet, tanpa komputasi awan Google Colab, serta hanya menggunakan dataset wajah "
        "sintetis demi mencegah kebocoran privasi identitas manusia nyata. Kondisi tersebut menuntut perencanaan "
        "lingkup berbasis prioritas *MoSCoW*, perancangan kontrak antarmuka dan praproses lintas bahasa yang "
        "presisi, serta pengendalian risiko teknis yang disiplin sejak minggu pertama proyek.",
    )

    rb.h2("1.2 Rumusan Masalah")
    rb.para(
        "Berdasarkan uraian latar belakang permasalahan operasional dan batasan rekayasa di atas, rumusan masalah "
        "dalam proyek pengembangan perangkat lunak SIAKAR ini ditetapkan sebagai berikut:",
        indent=True,
    )
    rb.numbered_list([
        "Bagaimana merencanakan, menjadwalkan, dan mengendalikan proyek pengembangan sistem presensi lintas "
        "platform (*mobile*, *backend* API, web administrasi, dan *pipeline* AI) dalam rentang waktu empat minggu "
        "menggunakan *Work Breakdown Structure* (WBS) dan manajemen risiko terukur?",
        "Bagaimana merancang dan melatih model deteksi wajah area oval serta model ekstraksi *embedding* wajah "
        "berbasis *Convolutional Neural Network* (CNN) secara mandiri dari nol menggunakan dataset sintetis "
        "DigiFace-1M yang dapat dieksekusi langsung di perangkat (*on-device*) melalui TensorFlow Lite dengan "
        "paritas numerik identik antara Python dan Dart?",
        "Bagaimana membangun arsitektur otoritatif di sisi *server* Laravel yang mengintegrasikan pengikatan "
        "perangkat (*device binding*), *liveness detection* Level 1 (*challenge-response*), *geofencing* berbasis "
        "rumus Haversine, pencocokan *cosine similarity* terenkripsi, pengamanan *private storage*, serta alur "
        "persetujuan izin berjenjang?",
        "Bagaimana memverifikasi kualitas fungsional, keamanan kontrak API, paritas model AI, dan kesiapan "
        "operasional sistem melalui rangkaian pengujian otomatis berlapis serta *User Acceptance Testing* (UAT)?",
    ])

    rb.h2("1.3 Tujuan Proyek")
    rb.para(
        "Sejalan dengan kebutuhan bisnis organisasi dan rumusan masalah rekayasa tersebut, tujuan yang hendak "
        "dicapai pada pelaksanaan proyek SIAKAR meliputi:",
        indent=True,
    )
    rb.numbered_list([
        "**Verifikasi Kehadiran dan Lokasi Akurat:** Memastikan presensi dilakukan secara sah oleh karyawan "
        "bersangkutan melalui pengenalan wajah *on-device* (TensorFlow Lite), *liveness detection* Level 1, "
        "*device binding* (`X-Device-Id`), serta validasi radius lokasi kantor (*geofencing* Haversine).",
        "**Pencatatan Absensi Cepat dan Rekapitulasi Otomatis:** Mempercepat pencatatan kehadiran masuk dan "
        "pulang harian tanpa perangkat mesin khusus serta menyajikan rekapitulasi otomatis melalui Dasbor KPI, "
        "grafik tren 14 hari kerja, koreksi absensi teraudit, dan ekspor laporan CSV.",
        "**Alur Pengajuan dan Persetujuan Izin yang Terlacak:** Menyediakan mekanisme digital terpusat untuk "
        "pengajuan izin, sakit, dan cuti oleh karyawan serta persetujuan atau penolakan dan pemantauan rekap "
        "kehadiran tim oleh atasan langsung secara atomik.",
        "**Pengamanan Data Biometrik Karyawan:** Menyimpan vektor *embedding* wajah terenkripsi (*Laravel Crypt*) "
        "sebagai data pencocokan utama serta menyimpan foto referensi dan bukti absensi pada *disk* `private` "
        "ber-otorisasi sehingga tidak diekspos ke akses publik.",
        "**Tata Kelola Proyek, Evaluasi Model AI, dan Penjaminan Mutu:** Mengelola proyek lintas disiplin melalui "
        "WBS `T-101`–`T-408`, melatih dan mengevaluasi model CNN *CosFace* serta detektor wajah dari nol terhadap "
        "*baseline* klasik HOG/LBP dengan kontrak paritas numerik `D-32`, serta memverifikasi kualitas melalui "
        "pengujian otomatis berlapis dan 8 skenario UAT.",
    ])

    rb.h2("1.4 Ruang Lingkup dan Batasan Proyek")
    rb.para(
        "Pengendalian cakupan proyek (*scope management*) pada SIAKAR menerapkan metode prioritas *MoSCoW* "
        "(*Must, Should, Could, Won't*) yang mengacu pada dokumen `PRD.md` dan `DECISIONS.md` agar seluruh "
        "kebutuhan esensial selesai tepat waktu tanpa mengalami pembengkakan fitur (*scope creep*). Rincian "
        "pemisahan fitur yang masuk ke dalam cakupan (*in-scope*) dan yang berada di luar cakupan (*out-of-scope*) "
        "disajikan pada Tabel 1.",
    )

    rb.add_academic_table(
        "Cakupan Fungsional dan Batasan Teknis Proyek SIAKAR (*In-Scope* vs *Out-of-Scope*)",
        ["Dimensi", "Cakupan Proyek (*In-Scope*)", "Di Luar Cakupan (*Out-of-Scope*)"],
        [
            [
                "Aplikasi *Mobile* (`mobile/`)",
                "Platform Android berbasis Flutter (*Clean Architecture* + Cubit): autentikasi & *device binding*, registrasi wajah 3–5 sampel oval, *check-in* & *check-out* dengan *Liveness* L1 + deteksi *Mock GPS*, beranda status harian, riwayat bulanan, pengajuan izin/sakit/cuti (+ lampiran), persetujuan izin bawahan, dan rekap tim untuk peran Atasan.",
                "Kompilasi aplikasi untuk sistem operasi iOS, sinkronisasi presensi mode luring (*offline queueing*), serta notifikasi *push* berbasis *Firebase Cloud Messaging* (FCM)."
            ],
            [
                "Sistem *Backend* & Web Admin (`admin/`)",
                "REST API `/api/v1` berautentikasi Laravel Sanctum + *middleware* `EnsureRole` & `EnsureDeviceBound`; Panel Web Admin berbasis Blade & Tailwind CSS: dasbor operasional HR (4 KPI + grafik batang bertumpuk 14 hari kerja *offline*), CRUD master (karyawan, departemen, jabatan, *shift*, jadwal, lokasi kantor, hari libur), *reset* wajah/perangkat, koreksi absensi wajib keterangan, dan laporan rekap + ekspor CSV.",
                "Panel admin berbasis Filament atau Flutter Web, integrasi perhitungan gaji (*payroll*) dan pajak, ekspor format PDF/XLSX kompleks, serta penjadwalan *cron job* otomatis penanda status `alpa` tengah malam."
            ],
            [
                "Kecerdasan Buatan (`ml/`)",
                "Pelatihan lokal di Python/TensorFlow CPU dari nol tanpa bobot pralatih di atas subset 1.000 identitas (72.000 citra) dataset sintetis DigiFace-1M; model `siakar_embedding.tflite` (128-d, verifikasi 1:1), model `detector.tflite` (`64×64`), *Liveness* L1 *challenge-response* dua langkah, pembanding *baseline* klasik HOG/LBP, serta uji paritas *golden vectors*.",
                "Pemanfaatan model pralatih (ML Kit, InsightFace, FaceNet, ArcFace, MobileNet, Haar/DNN OpenCV), pelatihan berbasis Google Colab/GPU awan, pengumpulan/penyimpanan dataset wajah manusia nyata, pengenalan 1:N (*open-set identification* seluruh karyawan), kuantisasi `int8`, serta *Liveness* pasif anti-*video replay*/topeng 3D."
            ],
            [
                "Keamanan & Privasi Data",
                "Penyimpanan kata sandi dengan `bcrypt`, enkripsi vektor *embedding* di MySQL via `Crypt` Laravel, penyimpanan foto referensi dan bukti presensi di *disk* `private` ber-otorisasi, pembatasan laju (*rate limiting*) login & absensi berbasis berkas (`CACHE_STORE=file`).",
                "Sertifikasi audit keamanan eksternal ISO 27001 dan infrastruktur *Hardware Security Module* (HSM) khusus."
            ],
        ],
        col_widths_cm=[2.8, 5.8, 5.4],
        font_size=9.5,
    )

    rb.h2("1.5 Manfaat Proyek")
    rb.para(
        "Pelaksanaan dan hasil akhir proyek SIAKAR memberikan manfaat nyata yang dapat ditinjau dari aspek "
        "akademik maupun aspek praktis operasional organisasi:",
    )
    rb.numbered_list([
        "**Manfaat Akademik:** Menjadi studi kasus komprehensif penerapan prinsip Manajemen Proyek Perangkat "
        "Lunak pada proyek lintas disiplin yang memadukan rekayasa perangkat lunak berarsitektur bersih, "
        "keamanan API berbasis otoritas peladen, serta pengembangan model *deep learning* dari nol dengan "
        "protokol evaluasi ilmiah yang jujur dan dapat direproduksi (*reproducible*).",
        "**Manfaat Praktis bagi Karyawan dan Atasan:** Menyediakan sarana presensi mandiri dan pengajuan izin "
        "yang transparan langsung dari ponsel masing-masing dalam hitungan detik, sekaligus memudahkan atasan "
        "langsung meninjau permohonan cuti/sakit dan memantau kedisiplinan anggota tim.",
        "**Manfaat Praktis bagi Bagian HRD/Admin:** Menghilangkan rekapitulasi manual melalui dasbor pemantauan "
        "harian, deteksi cepat catatan lupa presensi pulang (*missing checkout*), mekanisme koreksi teraudit "
        "dengan keterangan wajib, serta pengunduhan laporan CSV siap olah.",
    ])

    rb.h2("1.6 Sistematika Penulisan")
    rb.para(
        "Laporan akhir proyek ini diorganisasikan ke dalam enam bab utama yang saling berkaitan secara sistematis "
        "sebagai berikut:",
    )
    rb.bullet("**BAB I PENDAHULUAN:** Menguraikan latar belakang masalah, rumusan masalah, tujuan proyek, ruang lingkup dan batasan sistem, manfaat proyek, serta sistematika penulisan laporan.")
    rb.bullet("**BAB II LANDASAN TEORI DAN TINJAUAN TEKNOLOGI:** Membahas landasan konseptual manajemen proyek perangkat lunak, perhitungan *geofencing* Haversine, ekstraksi fitur wajah klasik (HOG/LBP) dan CNN *CosFace*, metrik biometrik (FAR, FRR, EER, ROC AUC), *liveness detection*, tumpukan teknologi aplikasi, serta notasi pemodelan sistem.")
    rb.bullet("**BAB III PERENCANAAN DAN MANAJEMEN PROYEK:** Memaparkan metodologi pengembangan dan tata kelola *monorepo* Git, kebutuhan bisnis (*Business Requirements* `BR-01`–`BR-07`), spesifikasi kebutuhan fungsional dan non-fungsional, rincian WBS beserta *Gantt Chart* pelaksanaan empat minggu, serta matriks risiko dan realisasi mitigasinya.")
    rb.bullet("**BAB IV ANALISIS DAN PERANCANGAN SISTEM:** Menyajikan rancangan arsitektur sistem terintegrasi, DFD Level 0–2, *Use Case Diagram*, *Activity Diagram*, *Flowchart* verifikasi biometrik & *geofencing*, *Sequence Diagram*, ERD dan kamus data 12 tabel, *Class Diagram*, kontrak REST API & keamanan, kontrak praproses AI `D-32`, serta rancangan antarmuka.")
    rb.bullet("**BAB V IMPLEMENTASI, EKSPERIMEN AI, DAN PENGUJIAN:** Mendokumentasikan realisasi implementasi *backend*/web admin dan aplikasi *mobile*, hasil eksperimen kuantitatif model AI beserta kurva evaluasi aktual, hasil pengujian otomatis lintas repositori, serta hasil UAT delapan skenario demo.")
    rb.bullet("**BAB VI PENUTUP:** Merangkum kesimpulan pencapaian proyek terhadap rumusan masalah, mengulas secara kritis keterbatasan teknis purwarupa, dan merumuskan saran pengembangan lanjutan.")


def build_bab_2(rb):
    rb.chapter("BAB II", "LANDASAN TEORI DAN TINJAUAN TEKNOLOGI", restart_page_one=False)

    rb.h2("2.1 Manajemen Proyek Perangkat Lunak")
    rb.para(
        "Manajemen Proyek Perangkat Lunak (MPPL) merupakan penerapan pengetahuan, keterampilan, perangkat, dan "
        "teknik rekayasa pada aktivitas proyek guna memenuhi persyaratan fungsional, mutu, jadwal, dan batasan "
        "sumber daya yang telah disepakati [1], [2]. Dalam kerangka *Project Management Body of Knowledge* "
        "(PMBOK), keberhasilan proyek berdurasi singkat sangat ditentukan oleh ketajaman dekomposisi lingkup "
        "melalui *Work Breakdown Structure* (WBS), identifikasi jalur kritis (*critical path*), manajemen risiko "
        "proaktif, dan penjaminan mutu (*Quality Assurance*) berkelanjutan.",
    )
    rb.para(
        "*Work Breakdown Structure* (WBS) memecah luaran proyek yang kompleks menjadi paket-paket kerja (*work "
        "packages*) berukuran kecil yang memiliki kriteria selesai (*Definition of Done*) terukur dan dapat "
        "diverifikasi secara independen [1]. Pada proyek perangkat lunak yang memuat komponen penelitian "
        "*Machine Learning*, alur data dan pelatihan model hampir selalu menempati jalur kritis karena aplikasi "
        "klien membutuhkan kontrak dimensi tensor, spesifikasi praproses, dan nilai ambang keputusan (*threshold*) "
        "sebelum integrasi ujung-ke-ujung dapat dituntaskan. Oleh sebab itu, penjadwalan berbasis iterasi mingguan "
        "dikombinasikan dengan pembekuan fitur (*feature freeze*) pada fase akhir menjadi strategi baku untuk "
        "menjamin stabilitas rilis [2].",
    )

    rb.h2("2.2 Sistem Absensi Digital dan Geofencing Berbasis Haversine")
    rb.para(
        "Sistem absensi berbasis lokasi menggunakan mekanisme *geofencing*, yakni pembatasan perimeter virtual "
        "berbentuk lingkaran di sekitar titik koordinat geografis kantor dengan jari-jari toleransi tertentu "
        "(`radius_meter`). Mengingat permukaan bumi berbentuk mendekati bola (*oblate spheroid*), perhitungan "
        "jarak permukaan (*great-circle distance*) antara koordinat perangkat pengguna (φ₁, λ₁) dan koordinat "
        "kantor (φ₂, λ₂) dalam satuan radian dihitung menggunakan rumus **Haversine** [3]:",
    )
    rb.formula_box(
        [
            "a = sin²(Δφ / 2) + cos(φ₁) · cos(φ₂) · sin²(Δλ / 2)",
            "c = 2 · atan2( √a , √(1 − a) ) ,     d = R · c",
        ],
        note="Keterangan: φ = lintang (latitude) dalam radian, λ = bujur (longitude) dalam radian, Δφ = φ₂ − φ₁, Δλ = λ₂ − λ₁, R = jari-jari rata-rata bumi (6.371.000 meter), dan d = jarak permukaan dalam meter.",
    )
    rb.para(
        "Apabila organisasi memiliki K lokasi kantor aktif, jarak efektif dievaluasi terhadap seluruh lokasi "
        "dan dinyatakan sah apabila terdapat setidaknya satu lokasi kantor ke-k yang memenuhi pertidaksamaan "
        "d_k ≤ r_k, dengan lokasi terdekat yang memenuhi syarat dicatat sebagai titik kehadiran. Untuk "
        "mencegah pemalsuan koordinat melalui aplikasi penyuntik lokasi palsu pada sistem operasi Android, "
        "lapisan akuisisi lokasi di sisi klien wajib memeriksa atribut `Position.isMocked` yang disediakan oleh "
        "*Location Manager* Android dan menghentikan proses presensi sebelum data dikirimkan.",
    )

    rb.h2("2.3 Pengenalan Wajah, Deteksi Area Oval, dan Liveness Detection")
    rb.h3("2.3.1 Metode Ekstraksi Fitur Klasik (HOG dan LBP) vs CNN CosFace")
    rb.para(
        "Sebelum berkembangnya jaringan saraf konvolusional dalam (*deep convolutional neural networks*), "
        "representasi citra wajah umumnya dibangun menggunakan deskriptor rekayasa tangan (*handcrafted features*) "
        "seperti *Histogram of Oriented Gradients* (HOG) [4] dan *Local Binary Patterns* (LBP) [5]. Deskriptor "
        "HOG membagi citra menjadi sel-sel spasial kecil dan mengakumulasi histogram arah gradien intensitas "
        "piksel untuk menangkap kontur struktural wajah, sedangkan LBP membandingkan intensitas setiap piksel "
        "pusat terhadap tetangga melingkarnya menjadi kode biner tekstur mikro. Meskipun ringan secara komputasi, "
        "kedua metode ini memetakan piksel secara kaku sesuai koordinat kisi spasial, sehingga sangat peka "
        "terhadap rotasi kepala, perubahan pencahayaan, dan oklusi aksesori seperti kacamata atau topi.",
    )
    rb.para(
        "Sebaliknya, *Convolutional Neural Network* (CNN) mempelajari hierarki filter konvolusi secara berjenjang "
        "mulai dari tepi lokal pada lapisan awal hingga struktur semantik identitas wajah pada lapisan dalam. "
        "Pada sistem verifikasi wajah modern (*open-set face verification*), jaringan dilatih untuk memetakan "
        "citra wajah ke dalam ruang vektor *embedding* berdimensi tetap e ∈ ℝ¹²⁸ yang dinormalisasi pada "
        "permukaan hipersfer satuan (‖e‖₂ = 1). Untuk memperbesar daya pisah antar-identitas dibanding *softmax "
        "cross-entropy* biasa, fungsi rugi **CosFace** (*Large Margin Cosine Loss*) [6] menambahkan penalti "
        "margin kosinus m > 0 dan faktor skala s > 0 pada logit kelas benar y:",
    )
    rb.formula_box(
        [
            "L_CosFace = − log [ exp(s · (cos θ_y − m)) / ( exp(s · (cos θ_y − m)) + Σ_{j≠y} exp(s · cos θ_j) ) ]",
        ],
        note="Pada proyek SIAKAR digunakan dimensi embedding d = 128, faktor skala s = 30,0, dan margin m = 0,15 yang diimplementasikan mandiri dari nol.",
    )

    rb.h3("2.3.2 Kemiripan Kosinus dan Metrik Evaluasi Biometrik")
    rb.para(
        "Setelah kepala klasifikasi dilepas saat tahap inferensi, pencocokan verifikasi satu-lawan-satu (1:1) "
        "antara vektor *embedding* uji (*probe*) u dan vektor referensi terdaftar (*gallery*) v dihitung "
        "menggunakan **kemiripan kosinus** (*cosine similarity*):",
    )
    rb.formula_box(
        "sim(u, v) = (u · v) / (‖u‖₂ · ‖v‖₂) ∈ [−1, 1]",
    )
    rb.para(
        "Pasangan dinyatakan cocok apabila sim(u, v) ≥ τ, dengan τ merupakan ambang keputusan (*threshold*) "
        "yang ditetapkan pada himpunan validasi. Kinerja sistem verifikasi biometrik diukur menggunakan empat "
        "metrik utama: (1) *False Acceptance Rate* (FAR), yakni proporsi pasangan beda identitas (*impostor*) "
        "yang keliru diterima; (2) *False Rejection Rate* (FRR), yakni proporsi pasangan identitas sama "
        "(*genuine*) yang keliru ditolak; (3) *Equal Error Rate* (EER), yakni nilai galat pada titik keseimbangan "
        "di mana FAR(τ) = FRR(τ); serta (4) *Area Under the Receiver Operating Characteristic Curve* (ROC AUC) "
        "dan *True Acceptance Rate* pada FAR rendah (`TAR@FAR=1%`). Semakin rendah EER dan semakin mendekati "
        "`1,0` nilai ROC AUC, semakin kuat kemampuan diskriminatif model pada identitas baru yang belum pernah "
        "dilihat saat pelatihan.",
    )

    rb.h3("2.3.3 Deteksi Wajah Area Oval dan Liveness Detection Level 1")
    rb.para(
        "Dalam pendekatan tanpa penyelarasan titik kunci wajah (*alignment-free*), aplikasi mengarahkan pengguna "
        "menempatkan wajah di dalam bingkai panduan berbentuk elips/oval di tengah pratinjau kamera. Sebuah "
        "jaringan CNN detektor ringan dilatih secara multi-tugas (*multi-task*) untuk memprediksi probabilitas "
        "keberadaan wajah p_face ∈ [0, 1] menggunakan *binary cross-entropy* sekaligus regresi kotak pembatas "
        "ternormalisasi [cx, cy, w, h] ∈ [0, 1]⁴ menggunakan *Smooth L1 / Huber loss*. Selanjutnya, untuk menahan "
        "serangan presentasi foto cetak statis sederhana tanpa membebani perangkat dengan model anti-*spoofing* "
        "berat, mekanisme *Liveness Detection* Level 1 menerapkan skema *challenge-response* dua tahap: sistem "
        "merekam kotak wajah acuan pada tahap pertama, memberikan instruksi aksi acak pada tahap kedua, lalu "
        "memverifikasi adanya perpindahan pusat kotak (Δcx, Δcy) atau perubahan skala ukuran wajah yang melampaui "
        "ambang gerak minimum selagi wajah tetap valid berada di dalam oval.",
    )

    rb.h2("2.4 Arsitektur Perangkat Lunak dan Tumpukan Teknologi")
    rb.para(
        "Sistem SIAKAR dibangun di atas tiga pilar teknologi utama yang dipilih berdasarkan kematangan ekosistem, "
        "kesesuaian terhadap pola arsitektur bersih, serta kemudahan integrasi model *on-device*:",
    )
    rb.numbered_list([
        "**Laravel, Sanctum, Blade, dan MySQL (`admin/`):** Laravel [7] menyediakan fondasi *backend* PHP yang "
        "terstruktur dengan pemisahan *Controller*, *FormRequest*, *Service Layer*, dan *Eloquent ORM* di atas "
        "basis data relasional MySQL. Laravel Sanctum menangani penerbitan token akses personal untuk aplikasi "
        "*mobile*, sedangkan antarmuka administrasi HRD dibangun menggunakan mesin templat **Blade** dan "
        "**Tailwind CSS** yang berbagi *design token* warna serta tipografi yang selaras dengan aplikasi *mobile*.",
        "**Flutter, *Clean Architecture*, Cubit, dan `tflite_flutter` (`mobile/`):** Kerangka kerja Flutter [8] "
        "memungkinkan pembangunan antarmuka *mobile* Android reaktif dari satu basis kode Dart. Kode aplikasi "
        "diorganisasikan mengikuti prinsip *Clean Architecture* (`presentation → domain ← data`) sehingga lapisan "
        "aturan bisnis (*Entity*, *Repository Interface*, dan *UseCase*) bebas dari ketergantungan *framework* UI "
        "maupun pustaka jaringan Dio. Manajemen *state* menggunakan pola **Cubit** (`flutter_bloc`) [10] dengan "
        "siklus status eksplisit (`initial`, `loading`, `success`, `failure`), sedangkan eksekusi model `.tflite` "
        "di perangkat ditangani oleh pustaka `tflite_flutter` [9].",
        "**Python, TensorFlow/Keras, dan TensorFlow Lite (`ml/`):** Seluruh pemrosesan dataset sintetis "
        "DigiFace-1M [11], pelatihan CNN dari nol, evaluasi metrik biometrik, hingga konversi grafik statis "
        "`FlatBuffer` (`.tflite`) dilaksanakan secara lokal menggunakan Python 3.10 dan TensorFlow/Keras [9] "
        "dengan alur pembacaan aliran disk `tf.data` yang hemat memori (RAM ≤ 8 GB).",
    ])

    rb.h2("2.5 Notasi Pemodelan Sistem")
    rb.para(
        "Perancangan sistem SIAKAR didokumentasikan secara menyeluruh menggunakan kombinasi pemodelan terstruktur "
        "dan pemodelan berorientasi objek standar rekayasa perangkat lunak [2]: (1) *Data Flow Diagram* (DFD) "
        "berjenjang Level 0, Level 1, dan Level 2 dengan notasi Yourdon & DeMarco untuk memetakan keseimbangan "
        "arus data (*data balancing*) antara entitas luar, proses bernomor hierarkis, dan penyimpanan data; "
        "(2) *Flowchart* algoritmik untuk memerinci logika komputasi verifikasi biometrik dan *geofencing* "
        "menggunakan simbol standar masukan, pemrosesan, sub-program (*predefined process*), percabangan, "
        "penyimpanan, dan tampilan layar; (3) diagram *Unified Modeling Language* (UML 2.5) yang mencakup *Use "
        "Case Diagram*, *Activity Diagram* lintas *swimlane*, *Sequence Diagram*, dan *Class Diagram*; serta "
        "(4) *Entity Relationship Diagram* (ERD) beserta kamus data untuk memodelkan relasi dan kardinalitas "
        "kedua belas tabel basis data relasional.",
    )
