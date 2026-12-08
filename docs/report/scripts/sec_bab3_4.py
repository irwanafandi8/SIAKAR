"""Bab III Perencanaan & Manajemen Proyek serta Bab IV Analisis & Perancangan Sistem."""
import os
from docx_engine import AcademicReportBuilder


def build_bab_3(rb: AcademicReportBuilder, diag_dir: str):
    rb.chapter("BAB III", "PERENCANAAN DAN MANAJEMEN PROYEK", restart_page_one=False)

    rb.h2("3.1 Metodologi Pengembangan dan Tata Kelola Repositori")
    rb.para(
        "Pelaksanaan proyek SIAKAR mengadopsi metodologi pengembangan iteratif-inkremental terstruktur berdurasi "
        "empat minggu (*time-boxed iterative delivery*) yang dikombinasikan dengan tata kelola repositori tunggal "
        "(*monorepo*) berbasis Git (`D-01`, `D-02`). Pemilihan pendekatan ini didasarkan pada karakteristik "
        "kebutuhan proyek yang telah terdokumentasi jelas pada tahap analisis sistem, namun mengandung komponen "
        "eksperimental berisiko tinggi pada *pipeline* pelatihan model kecerdasan buatan dari nol yang membutuhkan "
        "umpan balik verifikasi dini sebelum diintegrasikan ke aplikasi *mobile* dan *server*.",
    )
    rb.para(
        "Seluruh artefak rekayasa dikelola dalam empat direktori tingkat atas yang terisolasi secara tanggung "
        "jawab tetapi terikat oleh kontrak data bersama, yakni `ml/` (pelatihan dan ekspor model Python), `admin/` "
        "(*backend* REST API Laravel dan panel web Blade), `mobile/` (aplikasi Android Flutter), serta `docs/` "
        "(dokumen rujukan *project-kit* dan laporan). Untuk mencegah divergensi spesifikasi antar-anggota tim, "
        "ditetapkan hierarki sumber kebenaran tunggal (*Single Source of Truth*) dengan urutan otoritas tertinggi "
        "pada `DECISIONS.md`, diikuti oleh `PRD.md`, `DESIGN.md`, `API.md`, `ML_SPEC.md`, dan `TASKS.md`. Setiap "
        "perubahan skema basis data, kontrak *endpoint* JSON, maupun parameter praproses citra wajib diperbarui "
        "pada dokumen kontrak terlebih dahulu dan lulus rangkaian pengujian otomatis sebelum dinyatakan selesai.",
    )

    rb.h2("3.2 Business Requirements (Kebutuhan Bisnis)")
    rb.para(
        "Sebagai landasan penentuan fitur perangkat lunak, kebutuhan tingkat organisasi dirumuskan ke dalam tujuh "
        "kebutuhan bisnis utama (*Business Requirements*, `BR-01` s.d. `BR-07`) yang selaras dengan dokumen "
        "`PRD.md` dan aturan otoritas peladen pada `DECISIONS.md`. Setiap kebutuhan bisnis memiliki tingkat "
        "prioritas bisnis serta keterlacakan langsung terhadap modul implementasi sebagaimana disajikan pada Tabel 2.",
    )

    rb.add_academic_table(
        "Daftar *Business Requirements* (Kebutuhan Bisnis) Sistem SIAKAR (`BR-01` s.d. `BR-07`)",
        ["Kode", "Prioritas", "Pernyataan Kebutuhan Bisnis (*Business Requirement*)", "Keterlacakan Fitur"],
        [
            ["`BR-01`", "Tinggi", "Karyawan dapat absen masuk dan pulang dengan verifikasi wajah *on-device*, *liveness detection* Level 1, pengikatan perangkat (`device_id`), dan validasi lokasi GPS (*geofencing*).", "`FR-01`, `FR-03`, `FR-04`, `ML-01`–`ML-03`"],
            ["`BR-02`", "Tinggi", "Karyawan dapat mendaftarkan dan memperbarui wajah (*enrollment*); vektor biometrik disimpan sebagai *embedding* terenkripsi dan foto referensi disimpan pada *private storage*.", "`FR-02`, `D-65`, `D-66`"],
            ["`BR-03`", "Tinggi", "Sistem menentukan status Hadir atau Terlambat secara otomatis berdasarkan jadwal *shift*, toleransi keterlambatan, dan kalender hari libur nasional.", "`FR-03`, `FR-11`, `D-60`, `D-62`, `D-63`"],
            ["`BR-04`", "Tinggi", "Karyawan dapat mengajukan izin, sakit, atau cuti secara terpusat, dan atasan dapat menyetujui atau menolaknya dengan status yang terlacak.", "`FR-06`, `FR-07`, `D-68`"],
            ["`BR-05`", "Tinggi", "Admin/HRD dapat mengelola data master (karyawan, departemen, jabatan, *reset* wajah/perangkat, *shift*, jadwal, lokasi kantor, dan hari libur nasional).", "`FR-10`, `FR-11`, `D-67`"],
            ["`BR-06`", "Sedang", "Admin/HRD memperoleh dasbor pemantauan, laporan rekap absensi (ekspor CSV), serta dapat melakukan koreksi catatan absensi dengan keterangan wajib.", "`FR-12`, `FR-13`, `FR-14`, `D-69`"],
            ["`BR-07`", "Sedang", "Atasan dapat melihat rekapitulasi kehadiran bawahan/tim secara periodik.", "`FR-08`"],
        ],
        col_widths_cm=[1.5, 1.8, 7.7, 3.0],
        font_size=9.5,
        alignments=["center", "center", "left", "left"],
    )

    rb.h2("3.3 Analisis Kebutuhan Fungsional dan Non-Fungsional")
    rb.para(
        "Kebutuhan perangkat lunak diturunkan dari ketujuh kebutuhan bisnis utama (`BR-01` s.d. `BR-07`) di atas "
        "dan dipetakan ke setiap persona pengguna beserta prioritas *MoSCoW*-nya. Rincian kebutuhan fungsional "
        "sistem SIAKAR dirangkum pada Tabel 3, sedangkan spesifikasi kebutuhan non-fungsional beserta metode "
        "verifikasinya disajikan pada Tabel 4.",
    )

    rb.add_academic_table(
        "Spesifikasi Kebutuhan Fungsional Sistem SIAKAR Berdasarkan Peran Aktor",
        ["Kode", "Peran Aktor", "Deskripsi Kebutuhan Fungsional", "Prioritas", "Status"],
        [
            ["`FR-01`", "Semua Peran", "Autentikasi masuk (*login*), keluar (*logout*), dan pengikatan identitas perangkat keras (`device_id`) pada saat *login* perdana.", "*Must*", "Tercapai"],
            ["`FR-02`", "Karyawan & Atasan", "Pendaftaran wajah mandiri melalui pengambilan 3–5 sampel foto di dalam panduan oval beserta fitur pembaruan wajah (`replace=true`).", "*Must*", "Tercapai"],
            ["`FR-03`", "Karyawan & Atasan", "Presensi masuk (*check-in*) dengan verifikasi wajah *on-device*, tantangan *Liveness* L1, deteksi *Mock GPS*, *geofencing* Haversine, dan penentuan status `hadir` atau `terlambat` oleh waktu *server*.", "*Must*", "Tercapai"],
            ["`FR-04`", "Karyawan & Atasan", "Presensi pulang (*check-out*) pada baris kehadiran tanggal berjalan dengan validasi wajah, *liveness*, dan radius lokasi kantor.", "*Must*", "Tercapai"],
            ["`FR-05`", "Karyawan & Atasan", "Pemantauan status kehadiran dan jadwal *shift* hari ini di Beranda serta penelusuran riwayat kehadiran bulanan pribadi.", "*Must*", "Tercapai"],
            ["`FR-06`", "Karyawan & Atasan", "Pengajuan permohonan `izin`, `sakit`, atau `cuti` pada rentang tanggal disertai alasan dan unggahan lampiran bukti opsional.", "*Should*", "Tercapai"],
            ["`FR-07`", "Atasan", "Peninjauan dan pengambilan keputusan setujui/tolak atas pengajuan izin bawahan langsung (`id_atasan`) dalam satu transaksi basis data yang otomatis menulis status kehadiran.", "*Should*", "Tercapai"],
            ["`FR-08`", "Atasan", "Pemantauan rekapitulasi kehadiran anggota tim bawahan langsung berdasarkan filter rentang tanggal.", "*Should*", "Tercapai"],
            ["`FR-10`", "Admin HR", "Pengelolaan CRUD data master karyawan, departemen, jabatan, *shift*, jadwal kerja per tanggal, lokasi kantor, serta tindakan *reset* wajah dan *reset* perangkat.", "*Must*", "Tercapai"],
            ["`FR-11`", "Admin HR", "Pengelolaan CRUD kalender hari libur nasional yang otomatis memblokir presensi pada tanggal libur.", "*Should*", "Tercapai"],
            ["`FR-12`", "Admin HR", "Pemantauan dasbor KPI operasional, identifikasi catatan lupa *check-out*, dan koreksi status/jam absensi dengan alasan (`keterangan`) wajib.", "*Should*", "Tercapai"],
            ["`FR-13`", "Admin HR", "Penyajian tabel laporan rekapitulasi kehadiran per periode, departemen, atau individu karyawan.", "*Must*", "Tercapai"],
            ["`FR-14`", "Admin HR", "Pengunduhan rekapitulasi kehadiran ke dalam berkas format *Comma-Separated Values* (CSV).", "*Should*", "Tercapai"],
            ["`ML-01`", "Subsistem AI", "Pelatihan model *embedding* wajah CNN 128-d dari nol (*CosFace*), evaluasi klasifikasi & verifikasi, serta ekspor `siakar_embedding.tflite`.", "*Must*", "Tercapai"],
            ["`ML-02`", "Subsistem AI", "Pelatihan model detektor wajah oval `detector.tflite` (`64×64`) dari nol dengan keluaran skor wajah dan regresi kotak pembatas.", "*Must*", "Tercapai"],
            ["`ML-03`", "Subsistem AI", "Implementasi mekanisme *Liveness Detection* Level 1 berbasis *challenge-response* dua langkah di sisi klien.", "*Should*", "Tercapai"],
            ["`ML-04`", "Subsistem AI", "Implementasi dan evaluasi metode *baseline* klasik HOG, LBP, dan HOG+LBP beserta analisis perbandingan dan studi ablasi.", "*Should*", "Tercapai"],
        ],
        col_widths_cm=[1.5, 2.5, 6.4, 1.7, 1.9],
        font_size=9.5,
        alignments=["center", "left", "left", "center", "center"],
    )

    rb.add_academic_table(
        "Spesifikasi Kebutuhan Non-Fungsional Sistem SIAKAR",
        ["Kategori", "Spesifikasi Teknis Kebutuhan", "Metode Verifikasi"],
        [
            ["Kinerja (*Performance*)", "Inferensi detektor + *embedding* *on-device* ringan pada CPU ponsel Android dan target waktu transaksi presensi ujung-ke-ujung < 5 detik pada jaringan lokal.", "*Benchmark* 1 *epoch* lokal & uji perangkat fisik Android."],
            ["Keamanan (*Security*)", "*Hash* kata sandi `bcrypt`, autentikasi token Laravel Sanctum, pengikatan header `X-Device-Id`, enkripsi *embedding* via `Crypt` AES-256-CBC, *disk* foto `private`, dan *rate limiting*.", "*Feature test* otorisasi, uji akses negatif 401/403, dan audit kode."],
            ["Privasi Biometrik", "Pelatihan model 100% memakai data sintetis DigiFace-1M; pencocokan dilakukan di ruang vektor *embedding* tanpa mengekspos citra wajah ke publik; *embedding* disembunyikan dari respons JSON dan log.", "Pemeriksaan `.gitignore`, atribut `$hidden` model, dan audit respons API."],
            ["Portabilitas & Paritas", "Kontrak praproses citra `D-32` menghasilkan tensor yang identik secara numerik antara Python (`preprocess.py`) dan Dart (`preprocess.dart`) dengan kemiripan kosinus *golden vectors* ≥ `0,99`.", "Unit *test* paritas otomatis `m3_ml_parity_test.dart` dan `pytest`."],
            ["Keandalan (*Reliability*)", "Amplop respons JSON seragam (`ApiResponse`) dengan kode galat deterministik (`FACE_MISMATCH`, `OUT_OF_RADIUS`, `DEVICE_MISMATCH`, dll.) serta transaksi DB atomik pada persetujuan izin.", "50 pengujian otomatis PHPUnit & pemetaan `Failure` bertipe di Flutter."],
            ["Ketergunaan (*Usability*)", "Seluruh teks antarmuka berbahasa Indonesia, permintaan izin kamera/GPS kontekstual dengan layar penjelasan ramah pengguna, dan konsistensi *design token* antara Flutter dan Blade.", "Inspeksi antarmuka dan pelaksanaan 8 skenario UAT."],
        ],
        col_widths_cm=[3.0, 7.2, 3.8],
        font_size=9.5,
    )

    rb.h2("3.4 Struktur Rincian Kerja (WBS) dan Jadwal Pelaksanaan")
    rb.para(
        "Seluruh pekerjaan proyek dibagi ke dalam empat fase mingguan (28 hari kalender) yang mencakup empat jalur "
        "spesialisasi paralel: jalur *Machine Learning* (`ML`), jalur Aplikasi *Mobile* (`MOB`), jalur *Backend* "
        "API (`BE`), dan jalur Web Admin serta Dokumentasi (`ADM`/`DOC`). Jalur `ML` ditetapkan sebagai jalur "
        "kritis pada Minggu 1 dan Minggu 2 agar artefak `.tflite`, kontrak `preprocess.json`, dan nilai ambang "
        "`threshold.json` tersedia sebelum integrasi kamera *mobile* dan validasi *backend* diselesaikan pada "
        "Minggu 3. Rincian paket kerja `T-101` hingga `T-408` disajikan pada Tabel 5, dan visualisasi jadwal "
        "pelaksanaan proyek (*Gantt Chart*) ditampilkan pada Gambar 1.",
    )

    rb.add_academic_table(
        "Struktur Rincian Kerja (*Work Breakdown Structure*) Proyek SIAKAR Fase 1–4",
        ["Fase / Minggu", "ID Tugas", "Jalur", "Paket Kerja Utama & Kriteria Selesai", "Status"],
        [
            ["Fase 1 (Mgg 1)\nFondasi & Data", "`T-101` – `T-108`", "`ALL`, `ML`", "Inisialisasi *monorepo* & `.gitignore`, lingkungan Python/TensorFlow, penyiapan subset DigiFace-1M & 4.000 citra negatif sintetis, implementasi `preprocess.py` (`D-32`), *identity-disjoint split* A/B/C (`seed=42`), *baseline* HOG/LBP, serta *benchmark* 1 *epoch* CNN.", "Selesai (✅)"],
            ["Fase 1 (Mgg 1)\nFondasi *App*", "`T-111` – `T-122`", "`BE`, `MOB`", "Inisialisasi Laravel zona waktu `Asia/Jakarta` + Sanctum, migrasi 12 tabel & `DatabaseSeeder`, *endpoint* `/auth/login` (+ *device binding*), `/auth/logout`, `/me`, serta kerangka *Clean Architecture* Flutter + Dio *interceptor* + layar *Login*.", "Selesai (✅)"],
            ["Fase 1 (Mgg 1)\nSinkronisasi", "`T-131` – `T-132`", "`DOC`", "Penyelarasan dokumen analisis terhadap keputusan final `DECISIONS.md` §5 dan pelaporan progres Minggu 1.", "Selesai (✅)"],
            ["Fase 2 (Mgg 2)\nModel Inti AI", "`T-201` – `T-205`", "`ML`", "Arsitektur CNN *embedding* 128-d + `tf.data` + augmentasi, pelatihan penuh 30 *epoch* kepala *CosFace*, evaluasi klasifikasi & verifikasi + ambang `0,2167`, analisis ablasi, ekspor `siakar_embedding.tflite` + *golden vectors*, serta pelatihan & ekspor `detector.tflite` (`0,52`).", "Selesai (✅)"],
            ["Fase 2 (Mgg 2)\nLayanan Inti", "`T-211` – `T-233`", "`BE`, `MOB`, `ADM`", "`FaceMatchService` (*cosine*) & `GeofenceService` (Haversine), `/face/enroll` & `/face/status`, `/attendance/today|check-in|check-out|history`, port praproses Dart + `EmbeddingService`, modul kamera oval & GPS kontekstual, registrasi wajah *end-to-end*, serta layout & CRUD master Web Admin Blade.", "Selesai (✅)"],
            ["Fase 3 (Mgg 3)\nIntegrasi Penuh", "`T-301` – `T-333`", "`MOB`, `ML+MOB`, `BE`, `ADM`", "Integrasi presensi masuk/pulang *end-to-end*, layar Beranda/Riwayat/Profil, integrasi `DetectorService` & *Liveness* L1 dua langkah, *endpoint* & layar izin/persetujuan atasan/rekap tim, CRUD *shift*/jadwal/lokasi/hari libur, koreksi absensi, dasbor KPI, dan laporan CSV.", "Selesai (✅)"],
            ["Fase 4 (Mgg 4)\nStabilisasi & Akhir", "`T-401` – `T-408`", "`ALL`, `ML`, `DOC`", "Pembekuan fitur (*feature freeze*), perbaikan permanen `CACHE_STORE=file` & header `X-Device-Id`, `DemoDataSeeder`, audit 8 skenario demo (`DEMO_CHECKLIST.md`), finalisasi `analysis.md`, penyusunan laporan akhir MPPL & AI, serta persiapan presentasi akhir.", "Selesai (✅)"],
        ],
        col_widths_cm=[2.6, 2.3, 1.9, 5.5, 1.7],
        font_size=9.3,
        alignments=["left", "center", "center", "left", "center"],
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "01_gantt_chart.png"),
        "Jadwal Pelaksanaan Proyek (*Gantt Chart*) WBS SIAKAR Fase 1 sampai Fase 4 (`T-101` s.d. `T-408`)",
        max_width_cm=14.0,
    )

    rb.h2("3.5 Manajemen Risiko dan Realisasi Mitigasi")
    rb.para(
        "Sejak penyusunan dokumen `DECISIONS.md` §7 hingga tahap stabilisasi akhir `T-401`, tim proyek memantau "
        "delapan risiko teknis dan operasional beserta tindakan mitigasi nyatanya di dalam kode sumber. Evaluasi "
        "menyeluruh terhadap profil risiko dan realisasi mitigasinya didokumentasikan pada Tabel 6.",
    )

    rb.add_academic_table(
        "Matriks Risiko Proyek SIAKAR dan Realisasi Mitigasi Aktual",
        ["Kode", "Deskripsi Risiko", "Dampak", "Realisasi Mitigasi Aktual pada Proyek"],
        [
            ["`R-01`", "Waktu pelatihan CNN terlalu panjang atau kehabisan memori pada laptop CPU RAM 8 GB tanpa GPU.", "Tinggi", "Dilakukan *benchmark* 1 *epoch* terlebih dahulu (`benchmark_1epoch.md`: *throughput* `280,45` gambar/detik, puncak RAM hanya `551,44 MB` berkat aliran disk `tf.data`), penyimpanan *checkpoint* tiap *epoch*, dan *early stopping*."],
            ["`R-02`", "Selisih domain (*synthetic-to-real domain gap*) antara render 3D sintetis DigiFace-1M dan kamera depan ponsel nyata.", "Tinggi", "Penerapan augmentasi kecerahan/kontras, kabur Gaussian, rotasi/skala kecil saat latihan; pencatatan jujur batasan ilmiah di `analysis.md`; serta penyusunan protokol pencahayaan dan kontingensi demo di `DEMO_CHECKLIST.md`."],
            ["`R-03`", "Ketiadaan penyelarasan *landmark* wajah menyebabkan potongan kamera melenceng dari distribusi latih.", "Sedang", "Penyediaan bingkai panduan oval terkalibrasi (`0,70 × 0,85`) dan penyaringan otomatis melalui `detector.tflite` (skor ≥ `0,52`) sebelum *embedding* diekstraksi."],
            ["`R-04`", "Perbedaan pembulatan praproses citra antara Python dan Dart merusak akurasi *embedding* di ponsel.", "Kritis", "Penetapan kontrak matematis tunggal `D-32` (`floor` *crop*, *bilinear* `half_pixel` + `clamp_to_edge`, `anti_aliasing=false`, pembulatan `floor_half_up`), diverifikasi 100% identik oleh unit *test* *golden vectors*."],
            ["`R-05`", "Potensi pengiriman *embedding* palsu ke *endpoint* API karena ekstraksi dilakukan di sisi klien.", "Sedang", "Mitigasi berlapis di *server*: pengikatan perangkat `EnsureDeviceBound` (`X-Device-Id`), validasi dimensi & norma vektor, kewajiban unggah foto bukti privat, dan *rate limiting* `throttle:attendance`."],
            ["`R-06`", "Kegagalan konversi lapisan Keras ke format TensorFlow Lite atau pergeseran presisi numerik.", "Tinggi", "Arsitektur dibatasi hanya pada operator standar TFLite (`Conv2D`, `BatchNormalization`, `ReLU`, `GlobalAveragePooling2D`, `Dense`, `l2_normalize`), menghasilkan paritas kosinus Keras ↔ TFLite sebesar `1,0000`."],
            ["`R-07`", "Kegagalan HTTP 500 pada instalasi baru akibat *rate limiter* absensi mengakses tabel `cache` yang tidak dimigrasikan.", "Tinggi", "Temuan audit integrasi `T-401` diperbaiki permanen dengan menetapkan `CACHE_STORE=file` sebagai bawaan dan *failover* pada `admin/config/cache.php` serta `admin/.env.example`."],
        ],
        col_widths_cm=[1.3, 4.1, 1.6, 7.0],
        font_size=9.3,
        alignments=["center", "left", "center", "left"],
    )


def build_bab_4(rb: AcademicReportBuilder, diag_dir: str):
    rb.chapter("BAB IV", "ANALISIS DAN PERANCANGAN SISTEM", restart_page_one=False)

    # =========================================================================
    # 4.1 ARSITEKTUR SISTEM TERINTEGRASI
    # =========================================================================
    rb.h2("4.1 Arsitektur Sistem Terintegrasi")
    rb.para(
        "Arsitektur sistem SIAKAR dirancang mengikuti prinsip pemisahan tegas antara komputasi persepsi biometrik "
        "di tepi perangkat (*edge/on-device inference*) dan penegakan aturan bisnis yang terpusat secara otoritatif "
        "di sisi peladen (*server-authoritative architecture*, keputusan `D-28` dan `D-60`). Sebagaimana "
        "ditunjukkan pada Gambar 2, sistem terdiri atas empat subsistem yang saling terhubung melalui kontrak "
        "antarmuka eksplisit.",
    )
    rb.para(
        "Subsistem pertama adalah *Pipeline Machine Learning* (`ml/`) berbasis Python dan TensorFlow yang berjalan "
        "secara luring pada fase pengembangan untuk mengolah dataset sintetis DigiFace-1M, melatih model dari nol, "
        "mengevaluasi metrik, dan mengekspor berkas `siakar_embedding.tflite`, `detector.tflite`, `preprocess.json`, "
        "`threshold.json` (`0,2167`), serta `detector_threshold.json` (`0,52`). Artefak statis tersebut dibundel ke "
        "dalam aset aplikasi *mobile* Flutter (`mobile/assets/models/`) sehingga aplikasi dapat mengekstraksi fitur "
        "biometrik secara mandiri tanpa ketergantungan pada *runtime* Python saat beroperasi. Subsistem *mobile* "
        "berkomunikasi melalui protokol HTTPS JSON/*multipart* berautentikasi token Bearer Sanctum dan header "
        "`X-Device-Id` menuju *backend* Laravel (`/api/v1`), yang berbagi lapisan *Service*, penyimpanan berkas "
        "`private`, serta basis data MySQL `siakar` dengan subsistem Panel Web Admin berbasis Blade dan Tailwind CSS.",
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "02_arsitektur_sistem.png"),
        "Diagram Arsitektur Sistem Terintegrasi SIAKAR",
        max_width_cm=14.0,
    )

    # =========================================================================
    # 4.2 PEMODELAN ALIRAN DATA (DFD LEVEL 0, 1, DAN 2)
    # =========================================================================
    rb.h2("4.2 Pemodelan Aliran Data (DFD Level 0, Level 1, dan Level 2)")
    rb.para(
        "Pemodelan aliran data disusun menggunakan notasi Yourdon & DeMarco dengan menjaga kekekalan keseimbangan "
        "arus masuk dan arus keluar (*data flow balancing*) dari tingkat konteks hingga dekomposisi proses rinci. "
        "Sesuai pembaruan arsitektur `DECISIONS.md` §5, pada batas sistem antara pengguna *mobile* dan peladen, "
        "aliran biometrik yang dikirim menuju *backend* berupa vektor *embedding* 128 dimensi beserta koordinat "
        "GPS dan foto bukti, bukan foto mentah untuk diekstraksi di peladen.",
    )

    rb.h3("4.2.1 DFD Level 0 (Diagram Konteks)")
    rb.para(
        "Diagram Konteks pada Gambar 3 merepresentasikan keseluruhan sistem sebagai satu proses tunggal `0 Sistem "
        "Absensi Karyawan (SIAKAR)` yang berinteraksi dengan tiga entitas eksternal, yaitu **Karyawan**, **Atasan**, "
        "dan **Admin HR**. Karyawan mengirimkan kredensial dan `device_id`, sampel *embedding* registrasi wajah, "
        "data presensi harian, serta permohonan izin, dan menerima balasan berupa profil, status pendaftaran wajah, "
        "bukti kehadiran, serta pembaruan status izin. Entitas Atasan mengirimkan keputusan persetujuan atau "
        "penolakan izin serta menerima daftar pengajuan dan rekapitulasi kehadiran bawahan. Entitas Admin HR "
        "mengelola seluruh konfigurasi data master, jadwal kerja, tindakan *reset*, koreksi absensi, serta "
        "menerima pantauan dasbor operasional dan berkas ekspor CSV.",
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "03_dfd_level_0.png"),
        "DFD Level 0 (Diagram Konteks) Sistem Absensi Karyawan SIAKAR",
        max_width_cm=14.0,
    )

    rb.h3("4.2.2 DFD Level 1")
    rb.para(
        "Proses tunggal pada Diagram Konteks didekomposisi menjadi enam proses fungsional utama (`1.0` sampai "
        "`6.0`) dan enam penyimpanan data logis (`D1` sampai `D6`) sebagaimana disajikan pada Gambar 4 dan "
        "dirinci pada Tabel 7. Seluruh pertukaran data antar-penyimpanan wajib dimediasi oleh proses tanpa ada "
        "aliran langsung antar-entitas luar maupun antar-*data store*.",
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "04_dfd_level_1.png"),
        "DFD Level 1 — Dekomposisi Enam Proses Utama dan Enam *Data Store* SIAKAR",
        max_width_cm=14.0,
    )

    rb.add_academic_table(
        "Spesifikasi Proses Utama dan Pemetaan *Data Store* pada DFD Level 1",
        ["Kode", "Nama Proses / *Data Store*", "Deskripsi Tanggung Jawab & Pemetaan Tabel Fisik"],
        [
            ["`1.0`", "Autentikasi & *Device Binding*", "Memvalidasi kredensial pengguna, mengikat `device_id` pada *login* perdana, memeriksa kecocokan `X-Device-Id`, serta menerbitkan/mencabut token Sanctum maupun sesi admin."],
            ["`2.0`", "Registrasi Wajah", "Memvalidasi 3–5 vektor *embedding* wajah dari klien, menghitung rata-rata dan normalisasi L2, mengenkripsi vektor dengan `Crypt`, serta menyimpan foto referensi privat."],
            ["`3.0`", "Absensi Masuk & Pulang", "Memeriksa hari libur dan jadwal *shift*, memverifikasi *liveness*, *Mock GPS*, jarak Haversine lokasi kantor, dan kemiripan kosinus wajah, lalu mencatat transaksi presensi."],
            ["`4.0`", "Pengajuan & Persetujuan Izin", "Menyimpan pengajuan izin/sakit/cuti karyawan, memvalidasi wewenang atasan langsung, serta mengeksekusi transaksi persetujuan yang menyinkronkan baris status ke tabel absensi."],
            ["`5.0`", "Manajemen Master Data & Jadwal", "Menangani operasi CRUD karyawan, departemen, jabatan, *shift*, jadwal kerja, lokasi kantor, hari libur, serta *reset* data wajah dan ikatan perangkat."],
            ["`6.0`", "Monitoring, Koreksi & Laporan CSV", "Menyajikan agregasi KPI dasbor dan tren 14 hari kerja, memproses koreksi absensi disertai keterangan wajib, serta menghasilkan laporan rekapitulasi dan unduhan CSV."],
            ["`D1`", "Pengguna & Token Akses", "Memetakan tabel `pengguna` dan `personal_access_tokens`."],
            ["`D2`", "Data Wajah", "Memetakan tabel `data_wajah` beserta berkas `faces/*` pada *disk* `private`."],
            ["`D3`", "Absensi & Foto Bukti", "Memetakan tabel `absensi` beserta berkas `attendance/*` pada *disk* `private`."],
            ["`D4`", "Pengajuan Izin", "Memetakan tabel `pengajuan_izin` beserta berkas lampiran bukti."],
            ["`D5`", "Master Karyawan & Organisasi", "Memetakan tabel `karyawan`, `departemen`, dan `jabatan`."],
            ["`D6`", "Operasional Jadwal & Lokasi", "Memetakan tabel `jadwal_karyawan`, `shift`, `lokasi_kantor`, dan `hari_libur`."],
        ],
        col_widths_cm=[1.4, 4.2, 8.4],
        font_size=9.4,
        alignments=["center", "left", "left"],
    )

    rb.h3("4.2.3 DFD Level 2 Proses 3.0 (Absensi Masuk dan Pulang)")
    rb.para(
        "Mengingat proses `3.0 Absensi Masuk & Pulang` merupakan inti operasional sistem yang menggabungkan "
        "validasi aturan kerja, persepsi AI *on-device*, dan verifikasi spasial-biometrik *server*, proses ini "
        "diuraikan lebih lanjut menjadi lima sub-proses berurutan (`3.1` hingga `3.5`) pada Gambar 5. Sub-proses "
        "`3.1` memeriksa kalender `hari_libur`, ketersediaan `jadwal_karyawan`, dan status absensi harian pada `D3` "
        "guna mencegah presensi ganda (`ALREADY_CHECKED_IN` / `ALREADY_CHECKED_OUT`). Sub-proses `3.2` menjalankan "
        "deteksi area oval dan verifikasi *Liveness* L1 pada aliran kamera, dilanjutkan sub-proses `3.3` yang "
        "mengekstraksi vektor 128-d dan membandingkan skor *cosine similarity* terhadap *embedding* aktif dari `D2` "
        "(ambang ≥ 0,2167). Sub-proses `3.4` memvalidasi ketiadaan *Mock GPS* dan menghitung jarak Haversine "
        "terhadap `lokasi_kantor` di `D6`, sebelum akhirnya sub-proses `3.5` membukukan rekaman absensi beserta "
        "foto bukti privat ke `D3`.",
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "05_dfd_level_2_absensi.png"),
        "DFD Level 2 — Dekomposisi Rinci Proses `3.0 Absensi Masuk & Pulang` (`3.1` s.d. `3.5`)",
        max_width_cm=14.0,
    )

    # =========================================================================
    # 4.3 PEMODELAN BERORIENTASI OBJEK DAN ALUR PROSES
    # =========================================================================
    rb.h2("4.3 Pemodelan Berorientasi Objek dan Alur Proses")

    rb.h3("4.3.1 Use Case Diagram dan Skenario Fungsional")
    rb.para(
        "Interaksi fungsional antara ketiga aktor terhadap batas sistem SIAKAR dimodelkan pada *Use Case Diagram* "
        "(Gambar 6). Aktor **Atasan** dihubungkan dengan relasi *Generalization* menuju aktor **Karyawan** karena "
        "secara struktural seorang atasan juga berstatus karyawan aktif yang melaksanakan presensi wajah dan dapat "
        "mengajukan izin pribadi, di samping memiliki wewenang tambahan menyetujui izin bawahan dan melihat rekap "
        "tim. Sub-proses yang wajib dieksekusi di setiap pemanggilan *use case* induk dimodelkan melalui relasi "
        "`«include»` (validasi *device binding*, deteksi wajah oval & *liveness*, verifikasi kosinus & Haversine, "
        "serta pencatatan otomatis baris absensi saat izin disetujui), sedangkan perilaku opsional/kondisional "
        "dimodelkan melalui relasi `«extend»` (pendaftaran ulang wajah, unggah lampiran surat dokter, *reset* "
        "wajah/perangkat, dan ekspor berkas CSV). Ringkasan skenario *use case* inti disajikan pada Tabel 8.",
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "06_use_case.png"),
        "*Use Case Diagram* Lengkap Sistem Absensi Karyawan SIAKAR",
        max_width_cm=14.0,
    )

    rb.add_academic_table(
        "Ringkasan Skenario *Use Case* Utama Sistem SIAKAR",
        ["Use Case", "Aktor Utama", "Kondisi Awal (*Precondition*)", "Alur Utama & Kondisi Akhir (*Postcondition*)"],
        [
            ["Login & *Device Binding*", "Karyawan, Atasan", "Akun terdaftar aktif di tabel `pengguna`.", "Klien mengirim `username`, `password`, dan `device_id`. Jika `pengguna.device_id` kosong, *server* mengikat perangkat dan menerbitkan token Sanctum; jika berbeda, ditolak `403 DEVICE_MISMATCH`."],
            ["Registrasi Wajah (3–5 Foto Oval)", "Karyawan, Atasan", "Pengguna terautentikasi pada perangkat terikat dan izin kamera disetujui.", "Pengguna mengambil 3–5 foto wajah valid di bingkai oval (`detector.tflite` ≥ `0,52`), aplikasi mengekstraksi *embedding* 128-d per foto, *server* merata-ratakan, menormalisasi L2, mengenkripsi, dan mengaktifkan `data_wajah`."],
            ["Absen Masuk & Absen Pulang", "Karyawan, Atasan", "Wajah aktif terdaftar, hari kerja memiliki jadwal *shift*, bukan hari libur.", "Aplikasi memeriksa `!isMocked`, detektor oval, *Liveness* L1 dua langkah, dan mengirim *embedding* + GPS + foto. *Server* memvalidasi Haversine ≤ radius dan *cosine* ≥ `0,2167`, lalu menyimpan `absensi` (`hadir`/`terlambat`/jam pulang)."],
            ["Pengajuan & Persetujuan Izin", "Karyawan → Atasan", "Karyawan memiliki relasi `id_atasan` ke akun Atasan.", "Karyawan mengirim form izin (`menunggu`). Atasan langsung mengeksekusi *approve*/*reject*; bila disetujui, transaksi DB mengubah status pengajuan dan menyisipkan baris `absensi` (`izin`/`sakit`/`cuti`) pada tanggal terkait."],
            ["Monitoring, Koreksi & Ekspor CSV", "Admin HR", "Admin terautentikasi pada sesi web `/admin` (`role:admin`).", "Admin memantau 4 kartu KPI & tren 14 hari kerja, melakukan koreksi status/jam absensi disertai `keterangan` wajib, serta menyaring dan mengunduh laporan rekapitulasi CSV."],
        ],
        col_widths_cm=[3.0, 2.2, 3.2, 5.6],
        font_size=9.3,
    )

    rb.h3("4.3.2 Activity Diagram Lintas Swimlane")
    rb.para(
        "Untuk memvisualisasikan koordinasi aktivitas secara paralel maupun sekuensial antar-aktor dan subsistem, "
        "*Activity Diagram* pada Gambar 7 membagi tanggung jawab ke dalam tiga lajur (*swimlane*): **Karyawan / "
        "Atasan**, **Aplikasi Mobile (Flutter + TFLite On-Device)**, dan **Server Laravel API & Web Admin**. Pada "
        "alur absensi masuk dan pulang, balok sinkronisasi *Fork* dan *Join* memperlihatkan akuisisi sensor GPS "
        "serta pemrosesan biometrik kamera yang berjalan terkoordinasi di perangkat sebelum permintaan dikirimkan "
        "ke peladen.",
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "07_activity_diagram.png"),
        "*Activity Diagram* (*Swimlane*) Tiga Alur Bisnis Utama SIAKAR",
        max_width_cm=14.0,
    )

    rb.h3("4.3.3 Flowchart Algoritma Verifikasi Biometrik AI, Liveness L1, dan Geofencing")
    rb.para(
        "Urutan logika komputasi dari saat pengguna menekan tombol presensi hingga keputusan akhir disimpan ke "
        "basis data dipetakan pada *Flowchart* Gambar 8 menggunakan simbol standar. Zona pertama di perangkat "
        "Android mengeksekusi praproses kontrak `D-32`, sub-proses `detector.tflite` (ambang ≥ 0,52), "
        "sub-proses *Liveness* L1 *challenge-response*, pemeriksaan `isMocked == false`, dan ekstraksi "
        "`siakar_embedding.tflite` (`128-d`). Zona kedua di *server* Laravel membaca parameter otoritatif dari "
        "MySQL, menjalankan pemeriksaan berantai yang berhenti pada kegagalan pertama (*fail-fast*), menghitung "
        "jarak Haversine dan kemiripan kosinus (ambang ≥ 0,2167), menentukan status `hadir` atau `terlambat`, "
        "menyimpan bukti ke penyimpanan privat, serta mengembalikan hasil ke layar pengguna.",
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "08_flowchart_verifikasi_ai.png"),
        "*Flowchart* Algoritma Verifikasi Biometrik AI, *Liveness* L1, dan *Geofencing*",
        max_width_cm=14.0,
    )

    rb.h3("4.3.4 Sequence Diagram Autentikasi, Absen Masuk, dan Persetujuan Izin")
    rb.para(
        "Interaksi pertukaran pesan sinkron, pesan balikan (*return message*), pemanggilan diri (*self-message*), "
        "serta fragmen kondisional (`alt` dan `opt`) antar-objek perangkat lunak dirinci melalui dua *Sequence "
        "Diagram*. Gambar 9 menampilkan mekanisme autentikasi `/api/v1/auth/login`, pengikatan `device_id` perdana "
        "pada fragmen `opt`, percabangan penolakan `401 INVALID_CREDENTIALS` dan `403 DEVICE_MISMATCH`, serta "
        "pemeriksaan header `X-Device-Id` oleh *middleware* `EnsureDeviceBound` pada permintaan berikutnya. "
        "Selanjutnya, Gambar 10 memerinci urutan kolaborasi antara `AttendanceCaptureCubit`, layanan TFLite dan "
        "lokasi, `ApiClient`, `AttendanceController`, dan `AttendanceService` saat *check-in*, diikuti interaksi "
        "`ApprovalCubit`, `ApprovalController`, dan `LeaveService` dalam transaksi persetujuan izin oleh Atasan.",
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "09_sequence_auth.png"),
        "*Sequence Diagram* Autentikasi dan Pengikatan Perangkat (`X-Device-Id` / `DEVICE_MISMATCH`)",
        max_width_cm=14.0,
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "10_sequence_absensi_izin.png"),
        "*Sequence Diagram* Absen Masuk (*Check-In*) dan Persetujuan Izin Atasan",
        max_width_cm=14.0,
    )

    # =========================================================================
    # 4.4 PERANCANGAN BASIS DATA DAN STRUKTUR KELAS
    # =========================================================================
    rb.h2("4.4 Perancangan Basis Data dan Struktur Kelas")

    rb.h3("4.4.1 Entity Relationship Diagram (ERD) dan Kamus Data 12 Tabel")
    rb.para(
        "Skema basis data relasional MySQL `siakar` terdiri atas **12 tabel aktual** yang dikelola melalui migrasi "
        "terurut Laravel (`2026_11_20_000001` s.d. `2026_11_21_210434`). Kesebelas tabel domain SIAKAR menggunakan "
        "penamaan Bahasa Indonesia sesuai kamus data analisis dan menonaktifkan kolom waktu otomatis (`$timestamps "
        "= false`), sedangkan tabel ke-12 (`personal_access_tokens`) merupakan tabel standar Laravel Sanctum yang "
        "berelasi polimorfik `1:N` terhadap `pengguna.id_pengguna`. Pemodelan ERD lengkap dengan atribut kunci "
        "primer bergaris bawah (`PK`), kunci tamu (`FK`), kendala unik (`UQ`), belah ketupat relasi, relasi "
        "rekursif `karyawan.id_atasan`, serta kardinalitas *Crow's Foot* ditampilkan pada Gambar 11, dan rincian "
        "kamus data seluruh 12 tabel disajikan pada Tabel 9.",
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "11_erd_siakar.png"),
        "*Entity Relationship Diagram* (ERD) Lengkap 12 Tabel Basis Data SIAKAR",
        max_width_cm=14.0,
    )

    rb.add_academic_table(
        "Kamus Data Lengkap 12 Tabel Basis Data MySQL SIAKAR",
        ["No", "Nama Tabel", "Kunci Primer (PK)", "Kunci Tamu (FK) & Unik (UQ)", "Daftar Atribut Utama & Fungsi Penyimpanan"],
        [
            ["1", "`departemen`", "`id_departemen`", "—", "`nama_departemen` (`VARCHAR(100)`). Menyimpan unit kerja/divisi organisasi."],
            ["2", "`jabatan`", "`id_jabatan`", "—", "`nama_jabatan` (`VARCHAR(100)`). Menyimpan jenjang posisi struktural/fungsional."],
            ["3", "`karyawan`", "`id_karyawan`", "UQ: `nik`; FK: `id_departemen`, `id_jabatan`, `id_atasan` → `karyawan`", "`nama` (`VARCHAR(150)`), `jenis_kelamin` (`ENUM('L','P')`), `tanggal_lahir`, `email`, `no_hp`, `alamat`, `tanggal_masuk`, `status_aktif` (`BOOLEAN`). Entitas induk profil pegawai dan hierarki atasan-bawahan."],
            ["4", "`pengguna`", "`id_pengguna`", "UQ: `username`; FK: `id_karyawan` → `karyawan`", "`password_hash` (`VARCHAR(255)`), `role` (`ENUM('karyawan','atasan','admin')`), `device_id` (`VARCHAR(255)` nullable), `last_login` (`DATETIME`). Kredensial akun dan ikatan perangkat."],
            ["5", "`data_wajah`", "`id_wajah`", "FK: `id_karyawan` → `karyawan` (`CASCADE`)", "`embedding` (`LONGTEXT`, terenkripsi `Crypt`), `foto_referensi` (`VARCHAR(255)`), `tanggal_daftar` (`DATETIME`), `aktif` (`BOOLEAN`). Vektor referensi biometrik 128-d."],
            ["6", "`shift`", "`id_shift`", "—", "`nama_shift` (`VARCHAR(100)`), `jam_masuk` (`TIME`), `jam_pulang` (`TIME`), `toleransi_menit` (`INT`, bawaan `10`). Aturan jam kerja dan batas toleransi keterlambatan."],
            ["7", "`jadwal_karyawan`", "`id_jadwal`", "FK: `id_karyawan`, `id_shift`; UQ komposit: `(id_karyawan, tanggal)`", "`tanggal` (`DATE`). Penugasan *shift* harian tiap karyawan."],
            ["8", "`lokasi_kantor`", "`id_lokasi`", "—", "`nama_lokasi` (`VARCHAR(150)`), `latitude` (`DECIMAL(10,8)`), `longitude` (`DECIMAL(11,8)`), `radius_meter` (`INT`, bawaan `100`). Titik pusat dan radius *geofencing* kantor."],
            ["9", "`absensi`", "`id_absensi`", "FK: `id_karyawan`, `id_shift` (null), `id_lokasi` (null); UQ: `(id_karyawan, tanggal)`", "`tanggal`, `jam_masuk`, `jam_pulang`, `lat_masuk`, `long_masuk`, `lat_pulang`, `long_pulang`, `foto_masuk`, `foto_pulang`, `skor_wajah` (`DECIMAL(5,4)`), `status` (`ENUM('hadir','terlambat','izin','sakit','cuti','alpa')`), `keterangan`. Transaksi kehadiran harian."],
            ["10", "`pengajuan_izin`", "`id_izin`", "FK: `id_karyawan`, `id_penyetuju` → `karyawan` (null)", "`jenis` (`ENUM('izin','sakit','cuti')`), `tanggal_mulai`, `tanggal_selesai`, `alasan` (`TEXT`), `lampiran` (`VARCHAR(255)`), `status` (`ENUM('menunggu','disetujui','ditolak')`), `tanggal_pengajuan` (`DATETIME`)."],
            ["11", "`hari_libur`", "`id_libur`", "UQ: `tanggal`", "`tanggal` (`DATE`), `keterangan` (`VARCHAR(255)`). Kalender hari libur nasional yang memblokir presensi pada tanggal terkait."],
            ["12", "`personal_access_tokens`", "`id`", "UQ: `token`; Indeks polimorfik: `(tokenable_type, tokenable_id)`", "`name`, `token` (`VARCHAR(64)`), `abilities`, `last_used_at`, `expires_at`, `created_at`, `updated_at`. Penyimpanan token Bearer Laravel Sanctum."],
        ],
        col_widths_cm=[0.8, 2.7, 2.1, 3.3, 5.1],
        font_size=9.0,
        alignments=["center", "left", "left", "left", "left"],
    )

    rb.h3("4.4.2 Class Diagram Backend Laravel dan Mobile Clean Architecture")
    rb.para(
        "Struktur statis kelas beserta relasi pewarisan (*Generalization*), realisasi kontrak antarmuka "
        "(*Realization* `«interface»`), komposisi (*Composition* untuk entitas yang terikat `cascadeOnDelete`), "
        "agregasi (*Aggregation* untuk relasi `nullOnDelete`), asosiasi rekursif (*Self-Association*), dan "
        "ketergantungan (*Dependency*) lintas paket *Backend* maupun *Mobile* ditampilkan pada Gambar 12. Di sisi "
        "Flutter, `AttendanceCaptureCubit` dan `FaceEnrollmentCubit` hanya bergantung pada *UseCase* serta kontrak "
        "abstrak di paket `Domain`, sedangkan implementasi konkret `AttendanceRepositoryImpl`, "
        "`FaceEnrollmentRepositoryImpl`, `TfliteDetectorService`, dan `TfliteEmbeddingService` berada di lapisan "
        "`Data` dan `Core` yang disuntikkan melalui kontainer *Dependency Injection* `get_it` (`injection.dart`).",
    )

    rb.add_image_figure(
        os.path.join(diag_dir, "12_class_diagram.png"),
        "*UML Class Diagram* Arsitektur *Backend* Laravel dan *Mobile* Flutter *Clean Architecture*",
        max_width_cm=14.0,
    )

    # =========================================================================
    # 4.5 PERANCANGAN REST API DAN ARSITEKTUR KEAMANAN
    # =========================================================================
    rb.h2("4.5 Perancangan REST API dan Arsitektur Keamanan")
    rb.para(
        "Seluruh komunikasi antara aplikasi *mobile* dan *server* difasilitasi oleh 15 *endpoint* REST API berversi "
        "di bawah prefiks `/api/v1` yang dibungkus secara konsisten oleh kelas `ApiResponse` dengan format JSON "
        "`{ \"success\": bool, \"message\": string, \"data\": ..., \"code\": ... }`. Daftar lengkap kontrak rute "
        "REST API dirangkum pada Tabel 10.",
    )

    rb.add_academic_table(
        "Kontrak *Endpoint* REST API `/api/v1` Sistem SIAKAR",
        ["Metode", "Rute *Endpoint*", "Akses Peran", "Controller & Method", "Deskripsi Layanan & Kode Galat Utama"],
        [
            ["`POST`", "`/api/v1/auth/login`", "Publik (*throttled*)", "`AuthController@login`", "Validasi kredensial, ikat `device_id` perdana, terbitkan token Sanctum (`INVALID_CREDENTIALS`, `DEVICE_MISMATCH`)."],
            ["`POST`", "`/api/v1/auth/logout`", "`karyawan`, `atasan`", "`AuthController@logout`", "Mencabut token akses aktif pengguna saat ini."],
            ["`GET`", "`/api/v1/me`", "`karyawan`, `atasan`", "`AuthController@me`", "Mengambil profil pengguna, unit departemen/jabatan, dan status pendaftaran wajah."],
            ["`GET`", "`/api/v1/face/status`", "`karyawan`, `atasan`", "`FaceController@status`", "Memeriksa apakah karyawan telah memiliki `data_wajah` berstatus `aktif`."],
            ["`POST`", "`/api/v1/face/enroll`", "`karyawan`, `atasan`", "`FaceController@enroll`", "Menerima *multipart* 3–5 vektor *embedding* 128-d + `photo` (+ `replace`), enkripsi & simpan (`INVALID_EMBEDDING`, `FACE_ALREADY_ENROLLED`)."],
            ["`GET`", "`/api/v1/attendance/today`", "`karyawan`, `atasan`", "`AttendanceController@today`", "Mengembalikan informasi tanggal *server*, status `is_holiday`, jadwal *shift*, daftar lokasi kantor, dan status presensi hari ini."],
            ["`POST`", "`/api/v1/attendance/check-in`", "`karyawan`, `atasan`", "`AttendanceController@checkIn`", "Verifikasi berantai & catat jam masuk + status `hadir`/`terlambat` (`LIVENESS_FAILED`, `HOLIDAY`, `NO_SCHEDULE`, `ALREADY_CHECKED_IN`, `OUT_OF_RADIUS`, `FACE_MISMATCH`)."],
            ["`POST`", "`/api/v1/attendance/check-out`", "`karyawan`, `atasan`", "`AttendanceController@checkOut`", "Verifikasi berantai & lengkapi `jam_pulang` serta koordinat/foto pulang (`NOT_CHECKED_IN`, `ALREADY_CHECKED_OUT`, `OUT_OF_RADIUS`, `FACE_MISMATCH`)."],
            ["`GET`", "`/api/v1/attendance/history`", "`karyawan`, `atasan`", "`AttendanceController@history`", "Daftar riwayat kehadiran pribadi beserta rekap jumlah per status pada bulan terpilih (`?month=YYYY-MM`)."],
            ["`GET`", "`/api/v1/leaves`", "`karyawan`, `atasan`", "`LeaveController@index`", "Daftar permohonan izin/sakit/cuti milik pengguna beserta filter status."],
            ["`POST`", "`/api/v1/leaves`", "`karyawan`, `atasan`", "`LeaveController@store`", "Membuat pengajuan izin baru (*multipart* lampiran opsional) dengan deteksi tumpang tindih tanggal aktif."],
            ["`GET`", "`/api/v1/approvals`", "`atasan`", "`ApprovalController@index`", "Daftar pengajuan izin bawahan langsung (`id_atasan`) yang menunggu atau telah diproses."],
            ["`POST`", "`/api/v1/approvals/{id}/approve`", "`atasan`", "`ApprovalController@approve`", "Transaksi persetujuan izin oleh atasan langsung + penyisipan otomatis status `absensi` (`NOT_APPROVER`)."],
            ["`POST`", "`/api/v1/approvals/{id}/reject`", "`atasan`", "`ApprovalController@reject`", "Penolakan pengajuan izin oleh atasan langsung (`status = ditolak`)."],
            ["`GET`", "`/api/v1/team/recap`", "`atasan`", "`ApprovalController@recap`", "Rekapitulasi kehadiran seluruh anggota tim bawahan pada rentang `from`–`to`."],
        ],
        col_widths_cm=[1.3, 3.4, 2.0, 2.9, 4.4],
        font_size=8.9,
        alignments=["center", "left", "center", "left", "left"],
    )

    rb.para(
        "Keamanan berlapis ditegakkan melalui lima kontrol teknis utama: (1) autentikasi token `auth:sanctum` "
        "yang dipadukan dengan *middleware* `EnsureRole` untuk memisahkan hak akses `karyawan`, `atasan`, dan "
        "`admin`; (2) *middleware* `EnsureDeviceBound` yang memeriksa kecocokan header `X-Device-Id` pada setiap "
        "permintaan API terhadap `pengguna.device_id`; (3) enkripsi simetris terautentikasi AES-256-CBC melalui "
        "`Crypt::encryptString` Laravel pada kolom `data_wajah.embedding` sehingga kebocoran baca tabel tidak "
        "mendedahkan vektor biometrik mentah; (4) isolasi berkas foto wajah dan bukti presensi di `Storage::disk("
        "'private')` yang hanya dapat disajikan melalui rute ber-otorisasi admin; serta (5) pembatasan laju "
        "`throttle:login` dan `throttle:attendance` berbasis penyimpanan berkas (`CACHE_STORE=file`).",
    )

    # =========================================================================
    # 4.6 PERANCANGAN PIPELINE AI DAN KONTRAK PRAPROSES TUNGGAL D-32
    # =========================================================================
    rb.h2("4.6 Perancangan Pipeline AI dan Kontrak Praproses Tunggal D-32")
    rb.para(
        "Untuk menjamin ketiadaan kebocoran identitas antar-tahap pelatihan dan pengujian, subset **1.000 "
        "identitas** (`72.000` citra berukuran `112×112` piksel, 4 set aksesori × 18 citra per identitas) dari "
        "dataset sintetis DigiFace-1M dibagi secara deterministik (`seed = 42`) menggunakan pemisahan lepas "
        "per identitas (*identity-disjoint split*): **Kelompok A** terdiri atas `700` identitas untuk pelatihan "
        "(3 set aksesori = `37.800` citra latih dan 1 set aksesori ditahan = `12.600` citra uji klasifikasi "
        "tertutup), **Kelompok B** terdiri atas `150` identitas baru (`2.000` pasangan validasi seimbang) khusus "
        "untuk menetapkan ambang EER tanpa menyentuh data uji, serta **Kelompok C** terdiri atas `150` identitas "
        "baru lainnya (`2.000` pasangan uji seimbang) untuk pengukuran verifikasi terbuka akhir.",
    )
    rb.para(
        "Tantangan paling kritis dalam mengintegrasikan model TFLite ke Flutter adalah memastikan operasi "
        "praproses citra di Dart menghasilkan angka *floating-point* yang 100% identik dengan Python (`R-04`). "
        "Oleh sebab itu, ditetapkan kontrak matematis tunggal **`D-32`** pada `preprocess.json` yang menghilangkan "
        "seluruh perbedaan implementasi pustaka gambar bawaan:",
    )
    rb.add_code_block(
        '{\n'
        '  "input_size": 112,\n'
        '  "oval_center_x_ratio": 0.5, "oval_center_y_ratio": 0.5,\n'
        '  "oval_width_ratio": 0.70,   "oval_height_ratio": 0.85,\n'
        '  "crop_box_rounding": "floor",\n'
        '  "channel_order": "RGB",\n'
        '  "interpolation": "bilinear",\n'
        '  "coordinate_transformation_mode": "half_pixel",\n'
        '  "border_mode": "clamp_to_edge",\n'
        '  "anti_aliasing": false,\n'
        '  "uint8_rounding": "floor_half_up",\n'
        '  "normalization_mean": 127.5, "normalization_std": 127.5,\n'
        '  "output_dtype": "float32"\n'
        '}',
        title="Kontrak Tunggal Praproses Lintas Bahasa (ml/artifacts/preprocess.json ⇄ mobile/assets/models/preprocess.json)",
    )
    rb.para(
        "Arsitektur *backbone* `siakar_embedding.tflite` terdiri atas empat tahap blok konvolusi `Conv2D 3×3 + "
        "BatchNormalization + ReLU` dengan jumlah filter berturut-turut `[32, 64, 128, 256]` dan penurunan resolusi "
        "`stride = 2` (`112 → 56 → 28 → 14 → 7`), diikuti `GlobalAveragePooling2D`, lapisan linear `Dense(128)`, "
        "dan normalisasi `tf.math.l2_normalize` (`1.198.560` parameter). Selama pelatihan 30 *epoch* digunakan "
        "kepala *CosFace* (`scale = 30,0`, `margin = 0,15`) yang dilepas sebelum diekspor ke TFLite. Sementara itu, "
        "`detector.tflite` menerima potongan area oval berukuran `[1, 64, 64, 3]` melalui tiga blok konvolusi "
        "`[32, 64, 128]` dan lapisan `Dense(64)` untuk menghasilkan vektor `[1, 5]` berupa `[face_score, cx, cy, "
        "w, h]` dalam rentang `[0, 1]`. Keutuhan penyalinan artefak antara `ml/artifacts/` dan `mobile/assets/"
        "models/` diverifikasi melalui sidik jari kriptografis SHA-256 pada Tabel 11.",
    )

    rb.add_academic_table(
        "Spesifikasi Artefak Model AI dan Verifikasi Kesamaan Sidik Jari SHA-256 (`ml/` ⇄ `mobile/`)",
        ["Nama Berkas Artefak", "Ukuran Berkas", "Kontrak Bentuk Tensor / Nilai", "Nilai Hash SHA-256 Terverifikasi Identik"],
        [
            ["`siakar_embedding.tflite`", "4.788.748 B (4,57 MB)", "Input `[1,112,112,3]` → Output `[1,128]` L2-norm", "`356F35E6586D357A86F9C7CC678F74C48EA6D95B96240B0A9B5472E5E5DB9FB3`"],
            ["`detector.tflite`", "1.187.884 B (1,13 MB)", "Input `[1,64,64,3]` → Output `[1,5]` `[score,cx,cy,w,h]`", "`0019D68DC17FE989F3DEA2B636CD7ADF1302427F46E8C53481A4703D814570AB`"],
            ["`preprocess.json`", "394 B", "Kontrak numerik `D-32` (`half_pixel`, `floor_half_up`)", "`27168DB5A42E007F9A05CEAD4A392DB6EAF3537DEC859676B0B36C591FEA7416`"],
            ["`threshold.json`", "238 B", "`threshold = 0,2167` (titik EER validasi Kelompok B)", "`B85CD0DE74E440B7DD5CF1E305CDA1F9F41F315456533A070BEDC10DD5A1C4C0`"],
            ["`detector_threshold.json`", "242 B", "`threshold = 0,52` (F1 maksimum validasi detektor)", "`612B233B3BF2AADF9D63E6DAB80B6714EF866BA69906464B23FC16FDBC16236A`"],
        ],
        col_widths_cm=[3.3, 2.3, 3.8, 4.6],
        font_size=8.8,
    )

    # =========================================================================
    # 4.7 PERANCANGAN ANTARMUKA PENGGUNA (UI/UX)
    # =========================================================================
    rb.h2("4.7 Perancangan Antarmuka Pengguna (UI/UX)")
    rb.para(
        "Perancangan antarmuka SIAKAR mengusung sistem desain tunggal (*unified design tokens*, `DESIGN.md` §6) "
        "yang diterapkan seragam pada komponen Flutter (`mobile/lib/design/tokens.dart`) maupun komponen Blade "
        "Tailwind (`admin/resources/views/components/`). Palet warna utama memadukan hijau zamrud `#338F4A` "
        "(`primary`) sebagai penanda aksi utama dan keberhasilan verifikasi, biru dongker `#1E1E49` (`navy`) "
        "sebagai warna tipografi utama dan navigasi samping admin, latar hangat `#FFFEF2` (`background`) dengan "
        "permukaan kartu putih bersih `#FFFFFF` (`surface`) berbingkai `#CFDDD2` (`outline`), serta pasangan lencana "
        "status semantik kontras tinggi untuk status `hadir`, `terlambat`, `izin`/`sakit`/`cuti`, `menunggu`, dan "
        "`alpa`/`ditolak`.",
    )
    rb.para(
        "Pada aplikasi *mobile*, tata letak mengutamakan jangkauan satu tangan dengan area sentuh minimum `48 px`, "
        "permintaan izin kamera dan lokasi kontekstual satu kalimat sebelum dialog sistem muncul, serta hamparan "
        "panduan oval proporsional (`70% × 85%`) di atas pratinjau kamera yang dilengkapi indikator jarak kantor "
        "dan panduan langkah *Liveness* `1/2` menuju `2/2`. Rancangan sketsa tata letak antarmuka (*wireframe*) "
        "disediakan pada kotak Gambar 13.",
    )

    rb.add_placeholder_figure(
        "WIREFRAME ANTARMUKA MOBILE & WEB ADMIN SIAKAR (OPSIONAL)",
        "Tempelkan gambar kolase Wireframe / Mockup Figma antarmuka Mobile (Login, Beranda, Kamera Oval, Izin) "
        "dan Web Admin (Dasbor & Rekap) apabila diperlukan oleh lampiran desain kelas.",
        "Rancangan *Wireframe* Antarmuka Aplikasi *Mobile* dan Panel Web Admin SIAKAR",
        height_hint_lines=4,
    )
