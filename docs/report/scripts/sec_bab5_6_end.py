"""Bab V Implementasi/Eksperimen/Pengujian, Bab VI Penutup, Daftar Pustaka, dan Lampiran."""
import os
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
from docx_engine import AcademicReportBuilder, BLACK, set_east_asia_font


def build_bab_5(rb: AcademicReportBuilder, ml_reports_dir: str):
    rb.chapter("BAB V", "IMPLEMENTASI, EKSPERIMEN AI, DAN PENGUJIAN", restart_page_one=False)

    # =========================================================================
    # 5.1 IMPLEMENTASI BACKEND API DAN PANEL WEB ADMIN
    # =========================================================================
    rb.h2("5.1 Implementasi Backend API dan Panel Web Admin")
    rb.para(
        "Subsistem *backend* dan panel administrasi HRD diimplementasikan di dalam direktori `admin/` menggunakan "
        "kerangka kerja Laravel dengan pola arsitektur berlapis tipis: *Controller* menerima permintaan yang telah "
        "divalidasi oleh kelas *FormRequest* khusus (`AttendanceCheckRequest`, `FaceEnrollRequest`, "
        "`LeaveStoreRequest`, `TeamRecapRequest`, dan `KaryawanRequest`), kemudian mendelegasikan seluruh aturan "
        "bisnis ke empat kelas layanan inti, yaitu `FaceMatchService`, `GeofenceService`, `AttendanceService`, dan "
        "`LeaveService`. Seluruh respons JSON pada *namespace* `Api\\V1` diformat seragam melalui pembantu "
        "`ApiResponse` dan sumber daya transformasi (`UserResource`, `AttendanceResource`, `LeaveResource`) tanpa "
        "pernah menyertakan kolom sensitif `password_hash` maupun `data_wajah.embedding`.",
    )
    rb.para(
        "Pada sisi antarmuka administrasi web (`/admin`), `DashboardController` menyusun ringkasan eksekutif HR "
        "secara bebas kueri *N+1* dan aman terhadap pembagian nol pada basis data kosong (`0%`). Halaman dasbor "
        "menampilkan empat kartu *Key Performance Indicator* (KPI) interaktif (jumlah karyawan aktif beserta sub-"
        "informasi wajah terdaftar, jumlah *check-in* hari ini beserta persentase kehadiran bulan berjalan, jumlah "
        "pengajuan izin berstatus `menunggu`, serta jumlah catatan lupa *check-out* sebelum hari ini), satu grafik "
        "batang bertumpuk (*stacked bar chart*) tren kehadiran 14 hari kerja terakhir yang dirender 100% *offline* "
        "menggunakan CSS Tailwind dan HTML/SVG murni, tabel delapan aktivitas absensi terbaru lengkap dengan skor "
        "kemiripan wajah, panel pintasan koreksi cepat, serta daftar tiga hari libur nasional terdekat.",
    )
    rb.para(
        "Untuk mendukung demonstrasi operasional yang realistis tanpa mengganggu pengujian otomatis bawaan "
        "`DatabaseSeeder`, dibangun pula kelas pengisi data idempoten `DemoDataSeeder` yang memuat lima departemen, "
        "enam jabatan, empat variasi *shift*, tiga lokasi kantor (termasuk *Kantor Regional Surabaya* untuk simulasi "
        "penolakan *geofence*), kalender lengkap **17 Hari Libur Nasional Indonesia Tahun 2026**, dua belas akun "
        "karyawan fiktif dengan riwayat transaksi kehadiran 21 hari kerja (skor wajah valid `0,7800`–`0,9450`), "
        "tiga catatan lupa *check-out* untuk demonstrasi koreksi admin, serta tiga pengajuan izin aktif berstatus "
        "`menunggu` bagi akun Atasan, sambil menjaga akun demo `karyawan1` dan `karyawan2` tetap bersih pada "
        "tanggal hari ini (`today()`). Enam ruang dokumentasi antarmuka Panel Web Admin disediakan pada Gambar 14 "
        "hingga Gambar 19.",
    )

    admin_placeholders = [
        (
            "HALAMAN LOGIN PANEL WEB ADMIN (/admin/login)",
            "Tempelkan tangkapan layar halaman Login Web Admin SIAKAR dengan tema krem/hijau/navy pada peramban desktop.",
            "Tampilan Halaman *Login* Panel Web Admin SIAKAR (`/admin/login`)",
        ),
        (
            "DASBOR OPERASIONAL HR: 4 KPI & GRAFIK TREN 14 HARI KERJA (/admin)",
            "Tempelkan tangkapan layar Dasbor Admin yang menampilkan 4 kartu KPI, grafik batang bertumpuk 14 hari kerja offline, tabel aktivitas terbaru, dan panel koreksi cepat.",
            "Tampilan Dasbor Operasional HR dengan Kartu KPI dan Grafik Tren 14 Hari Kerja (`/admin`)",
        ),
        (
            "MANAJEMEN DATA KARYAWAN & AKSI RESET WAJAH / PERANGKAT (/admin/karyawan)",
            "Tempelkan tangkapan layar tabel daftar karyawan lengkap dengan fitur pencarian, status aktif, tombol Reset Wajah, dan Reset Perangkat.",
            "Tampilan Manajemen Data Karyawan serta Fitur *Reset* Wajah dan Perangkat (`/admin/karyawan`)",
        ),
        (
            "PENGATURAN LOKASI KANTOR & HARI LIBUR NASIONAL 2026 (/admin/lokasi & /admin/hari-libur)",
            "Tempelkan tangkapan layar konfigurasi koordinat/radius Lokasi Kantor dan daftar 17 Hari Libur Nasional Indonesia Tahun 2026.",
            "Tampilan Konfigurasi *Geofencing* Lokasi Kantor dan Kalender Hari Libur Nasional 2026",
        ),
        (
            "MONITORING & KOREKSI ABSENSI WAJIB KETERANGAN (/admin/absensi)",
            "Tempelkan tangkapan layar daftar monitoring absensi (catatan lupa checkout) dan formulir koreksi status/jam absensi dengan alasan wajib.",
            "Tampilan *Monitoring* dan Formulir Koreksi Absensi Karyawan (`/admin/absensi`)",
        ),
        (
            "REKAPITULASI LAPORAN KEHADIRAN & EKSPOR CSV (/admin/laporan)",
            "Tempelkan tangkapan layar halaman Laporan Rekapitulasi periode/departemen beserta hasil berkas unduhan CSV.",
            "Tampilan Halaman Laporan Rekapitulasi Kehadiran dan Hasil Ekspor Berkas CSV (`/admin/laporan`)",
        ),
    ]
    for btitle, instr, cap in admin_placeholders:
        rb.add_placeholder_figure(btitle, instr, cap, height_hint_lines=3)

    # =========================================================================
    # 5.2 IMPLEMENTASI APLIKASI MOBILE ANDROID
    # =========================================================================
    rb.h2("5.2 Implementasi Aplikasi Mobile Android")
    rb.para(
        "Aplikasi *mobile* Android dibangun di dalam direktori `mobile/` menggunakan Flutter dengan struktur "
        "*Clean Architecture* murni (`presentation → domain ← data`), manajemen *state* Cubit (`AuthCubit`, "
        "`TodayAttendanceCubit`, `FaceEnrollmentCubit`, `AttendanceCaptureCubit`, `HistoryCubit`, `ProfileCubit`, "
        "`LeaveCubit`, `ApprovalCubit`, dan `TeamRecapCubit`), injeksi ketergantungan terpusat `get_it` pada "
        "`injection.dart`, serta navigasi deklaratif `go_router` pada `app_router.dart`. Setiap pengiriman HTTP "
        "melalui `ApiClient` (Dio) secara otomatis melampirkan token Bearer Sanctum dan identitas perangkat dari "
        "`FlutterSecureStorage` ke dalam header `X-Device-Id`, serta memetakan kode kesalahan API ke objek "
        "`Failure` berbahasa Indonesia yang jelas.",
    )
    rb.para(
        "Di lapisan `core/ml` dan `core/device`, kelas `PreprocessService` merealisasikan pemotongan kotak oval "
        "pembulatan `floor`, interpolasi *bilinear* `half_pixel` dengan batas `clamp_to_edge` tanpa *anti-aliasing*, "
        "pembulatan `floor_half_up`, dan normalisasi `[-1, 1]`. Kelas `TfliteDetectorService` menjalankan model "
        "`detector.tflite` (`64×64`) melalui `FaceInOvalValidator` untuk menolak tangkapan kamera yang tidak memuat "
        "wajah valid di dalam bingkai oval sebelum inferensi berat dijalankan. Pada saat *check-in* maupun "
        "*check-out*, `LivenessService` mengorkestrasi tantangan *Liveness* Level 1 dua langkah (`Langkah 1/2` "
        "perekaman posisi awal di dalam oval dilanjutkan `Langkah 2/2` verifikasi pergeseran posisi/skala sesuai "
        "instruksi acak), sementara `LocationService` memverifikasi izin GPS kontekstual, menghitung estimasi jarak "
        "ke kantor terdekat, dan memblokir perangkat apabila `position.isMocked` bernilai benar (`MOCK_LOCATION_"
        "DETECTED`). Enam ruang dokumentasi tangkapan layar aplikasi pada ponsel fisik Samsung disajikan pada "
        "Gambar 20 hingga Gambar 25.",
    )

    mobile_placeholders = [
        (
            "LOGIN & BERANDA UTAMA APLIKASI MOBILE",
            "Tempelkan kolase tangkapan layar ponsel Samsung: (kiri) layar Login, (kanan) layar Beranda yang menampilkan jadwal shift, status wajah terdaftar, dan tombol Absen Masuk/Pulang.",
            "Tampilan Layar *Login* dan Beranda Utama Aplikasi *Mobile* SIAKAR pada Perangkat Samsung",
        ),
        (
            "REGISTRASI WAJAH MANDIRI DENGAN PANDUAN OVAL (3–5 FOTO)",
            "Tempelkan tangkapan layar penjelasan izin kamera kontekstual, pengambilan 3–5 sampel wajah di dalam bingkai oval, dan konfirmasi Registrasi Wajah Berhasil.",
            "Tampilan Alur Registrasi Wajah Mandiri dengan Panduan Bingkai Oval (`3–5` Sampel)",
        ),
        (
            "ABSEN MASUK & TANTANGAN LIVENESS LEVEL 1 (LANGKAH 1/2 DAN 2/2)",
            "Tempelkan tangkapan layar kartu estimasi jarak GPS, kamera oval Langkah 1/2 & instruksi gerakan Langkah 2/2, serta layar Absen Masuk Berhasil (status HADIR/TERLAMBAT & skor kemiripan).",
            "Tampilan Alur Presensi Masuk dengan Tantangan *Liveness* L1 (`1/2` – `2/2`) dan Bukti Keberhasilan",
        ),
        (
            "PENOLAKAN VERIFIKASI: NON-WAJAH, LIVENESS GAGAL & DI LUAR RADIUS",
            "Tempelkan kolase tangkapan layar pesan penolakan Bahasa Indonesia saat bingkai tanpa wajah (FACE_NOT_IN_OVAL), di luar radius kantor (OUT_OF_RADIUS), atau wajah berbeda (FACE_MISMATCH).",
            "Tampilan Penanganan Penolakan Non-Wajah, Kegagalan *Liveness*, dan *Geofence* di Luar Radius",
        ),
        (
            "RIWAYAT ABSENSI BULANAN & PROFIL PENGGUNA",
            "Tempelkan tangkapan layar daftar Riwayat Kehadiran bulanan berlencana status serta layar Profil Karyawan (termasuk opsi Perbarui Wajah & Keluar).",
            "Tampilan Layar Riwayat Absensi Bulanan dan Profil Pengguna",
        ),
        (
            "PENGAJUAN IZIN KARYAWAN & PERSETUJUAN / REKAP TIM ATASAN",
            "Tempelkan kolase tangkapan layar form Pengajuan Izin pada akun Karyawan serta tab Persetujuan Izin dan Rekap Tim Bawahan pada akun Atasan.",
            "Tampilan Fitur Pengajuan Izin Karyawan serta Persetujuan dan Rekap Tim pada Peran Atasan",
        ),
    ]
    for btitle, instr, cap in mobile_placeholders:
        rb.add_placeholder_figure(btitle, instr, cap, height_hint_lines=3)

    # =========================================================================
    # 5.3 HASIL EKSPERIMEN DAN EVALUASI MODEL AI
    # =========================================================================
    rb.h2("5.3 Hasil Eksperimen dan Evaluasi Model AI")

    rb.h3("5.3.1 Pengukuran Benchmark Pelatihan Lokal CPU")
    rb.para(
        "Sebelum menetapkan jadwal pelatihan penuh 30 *epoch* di atas CPU lokal tanpa akselerator GPU (`R-01`), "
        "dilakukan pengukuran *benchmark* satu *epoch* penuh (`ml/reports/benchmark_1epoch.md`) pada resolusi input "
        "`112×112×3` dengan `batch_size = 32` menggunakan pipeline pembacaan disk bertahap `tf.data`. Sebagaimana "
        "dirinci pada Tabel 12, *throughput* tunak (*steady-state*) mencapai `280,45` gambar/detik dengan puncak "
        "pemakaian memori proses (*Peak Working Set*) hanya sebesar `551,44 MB`—sangat aman di bawah batas RAM "
        "laptop `8 GB`. Berdasarkan pengukuran empiris tersebut, kapasitas pelatihan dinaikkan ke konfigurasi penuh "
        "**1.000 identitas** (`37.800` citra latih pada Kelompok A) dengan waktu satu *epoch* sekitar `134,8` detik.",
    )

    rb.add_academic_table(
        "Hasil Pengukuran *Benchmark* 1 *Epoch* CNN *Embedding* pada CPU Lokal (`benchmark_1epoch.md`)",
        ["Parameter / Metrik Pengukuran", "Nilai Aktual Terukur", "Implikasi Rekayasa pada Pelatihan Penuh"],
        [
            ["Jumlah parameter *backbone* CNN", "`1.198.560` parameter", "Menghasilkan berkas `siakar_embedding.tflite` `float32` berukuran `4,57 MB`."],
            ["Waktu pemanasan graf (*step* ke-1)", "`2,019` detik", "Overhead kompilasi graf `tf.function` hanya terjadi sekali di awal pelatihan."],
            ["Rata-rata waktu per *batch* (`batch=32`)", "`114,03 ms`", "Laju pemrosesan stabil sebesar `280,45` gambar/detik pada CPU."],
            ["Waktu dinding (*wall-clock*) 1 *epoch* (350 kelas)", "`69,981` detik (`18.900` citra)", "Ekstrapolasi linier 1.000 identitas (`37.800` citra) membutuhkan ±`67,4` menit untuk 30 *epoch*."],
            ["RAM proses awal → puncak (*Peak RSS*)", "`276,81 MB` → `551,44 MB`", "Membuktikan `tf.data` + `prefetch` mencegah pemuatan seluruh dataset ke memori utama."],
        ],
        col_widths_cm=[4.8, 3.8, 5.4],
        font_size=9.4,
    )

    rb.h3("5.3.2 Perbandingan Kuantitatif Baseline Klasik (HOG/LBP) vs CNN CosFace")
    rb.para(
        "Pelatihan model utama `main_cnn` (`embedding_dim = 128`, `input_size = 112`, kepala *CosFace* `s = 30,0`, "
        "`m = 0,15`, augmentasi aktif, 30 *epoch*) menurunkan *training loss* secara konsisten dari `11,2325` pada "
        "*epoch* awal menjadi `0,1081` pada *epoch* ke-30, sementara akurasi validasi set aksesori tertahan "
        "meningkat dari `1,22%` hingga mencapai puncak `81,25%` (`80,94%` pada akhir *epoch* ke-30). Kurva riwayat "
        "pelatihan aktual ditunjukkan pada Gambar 26.",
    )

    rb.add_image_figure(
        os.path.join(ml_reports_dir, "training_curves_main_cnn.png"),
        "Kurva Konvergensi *Loss* dan Akurasi Pelatihan 30 *Epoch* Model CNN *CosFace* (`main_cnn`)",
        max_width_cm=13.6,
    )

    rb.para(
        "Seluruh metode dievaluasi di bawah protokol yang 100% identik (`ML_SPEC.md` §6): uji klasifikasi tertutup "
        "pada set aksesori ke-4 yang ditahan dari Kelompok A, pemilihan ambang verifikasi optimal τ berdasarkan "
        "titik *Equal Error Rate* (EER) pada `2.000` pasangan validasi Kelompok B (`150` identitas tak terlihat), "
        "lalu penerapan ambang tersebut apa adanya pada `2.000` pasangan uji Kelompok C (`150` identitas uji murni "
        "tak terlihat). Perbandingan metrik lengkap antara `HOG`, `LBP`, `HOG_LBP`, dan `main_cnn` dirangkum pada "
        "Tabel 13, sedangkan perbandingan kurva ROC dan titik EER divisualisasikan pada Gambar 27 dan Gambar 28.",
    )

    rb.add_academic_table(
        "Perbandingan Kuantitatif *Baseline* Klasik (HOG, LBP, HOG+LBP) terhadap CNN *CosFace* dari Nol (`ml/reports/`)",
        [
            "Model / Metode",
            "Top-1 Cls (A)",
            "Top-5 Cls (A)",
            "Ambang Val (B)",
            "Val EER (B)",
            "Test FAR (C)",
            "Test FRR (C)",
            "Test EER (C)",
            "Test ROC AUC",
            "TAR @FAR=1%",
            "Verif Acc (C)",
        ],
        [
            ["*Baseline* `HOG`", "`11,02%`", "`24,98%`", "`0,7170`", "`0,4080`", "`0,4200`", "`0,4220`", "`0,4210`", "`0,6240`", "`10,30%`", "`57,90%`"],
            ["*Baseline* `LBP`", "`1,56%`", "`5,74%`", "`0,9292`", "`0,4740`", "`0,4670`", "`0,4760`", "`0,4710`", "`0,5536`", "`4,20%`", "`52,85%`"],
            ["*Baseline* `HOG+LBP`", "`11,52%`", "`24,81%`", "`0,8178`", "`0,4200`", "`0,4430`", "`0,4320`", "`0,4350`", "`0,6031`", "`10,00%`", "`56,25%`"],
            ["**CNN `main_cnn` (*CosFace*)**", "**`80,94%`**", "**`90,15%`**", "**`0,2167`**", "**`0,1110`**", "**`0,1060`**", "**`0,1080`**", "**`0,1080`**", "**`0,9588`**", "**`61,60%`**", "**`89,30%`**"],
        ],
        col_widths_cm=[2.5, 1.15, 1.15, 1.25, 1.1, 1.1, 1.1, 1.15, 1.2, 1.15, 1.15],
        font_size=8.3,
        alignments=["left"] + ["center"] * 10,
    )

    rb.add_image_figure(
        os.path.join(ml_reports_dir, "baseline_roc_eer.png"),
        "Kurva ROC dan Titik EER Metode *Baseline* Klasik (`HOG`, `LBP`, dan `HOG+LBP`) pada Himpunan Uji Kelompok C",
        max_width_cm=13.4,
    )

    rb.add_image_figure(
        os.path.join(ml_reports_dir, "cnn_roc_eer_main_cnn.png"),
        "Kurva ROC (`AUC = 0,9588`) dan Distribusi Skor Verifikasi Model CNN *CosFace* (`main_cnn`, EER `= 0,1080`)",
        max_width_cm=13.4,
    )

    rb.para(
        "Data pada Tabel 13 memperlihatkan lompatan kinerja yang sangat tegas: deskriptor statis `HOG`, `LBP`, "
        "maupun penggabungan keduanya gagal menangani variasi pose tiga dimensi, pencahayaan, dan pergantian set "
        "aksesori pada DigiFace-1M sehingga menghasilkan EER di kisaran `0,4210`–`0,4710` dan ROC AUC hanya "
        "`0,5536`–`0,6240`. Sebaliknya, CNN *CosFace* yang dilatih dari nol memangkas laju kesalahan EER hampir "
        "empat kali lipat menjadi **`0,1080`**, menaikkan ROC AUC ke **`0,9588`**, meningkatkan `TAR@FAR=1%` enam "
        "kali lipat menjadi **`61,60%`** (`40,80%` pada `FAR=0,1%`), serta mencapai akurasi verifikasi **`89,30%`** "
        "pada identitas uji baru menggunakan ambang validasi `0,2167` yang disinkronkan langsung ke `admin/config/"
        "face.php`. Saat diekspor ke `siakar_embedding.tflite`, pengujian terhadap lima sampel *golden vectors* "
        "menunjukkan kemiripan kosinus minimum antara model Keras dan interpreter TFLite sebesar **`1,0000`**.",
    )

    rb.h3("5.3.3 Hasil Evaluasi Model Detektor Wajah Area Oval")
    rb.para(
        "Model kedua, `detector.tflite` (`64×64`), dilatih dari nol menggunakan `4.000` potongan positif wajah "
        "sintetis DigiFace-1M yang digeser/diskalakan secara acak di area oval dan `4.000` citra non-wajah "
        "prosedural sintetis (`negative_dataset_stats.json`, tanpa satu pun foto wajah manusia nyata sesuai `D-40` "
        "dan `D-44`). Ambang klasifikasi dipilih dari skor F1 maksimum pada `1.200` sampel validasi (`threshold = "
        "0,52`), kemudian diuji pada `1.200` sampel uji independen sebagaimana disajikan pada Tabel 14.",
    )

    rb.add_academic_table(
        "Hasil Evaluasi Kuantitatif Model Detektor Wajah Oval `detector.tflite` (`detector_metrics.csv`)",
        ["Himpunan Evaluasi", "Jumlah Sampel", "Ambang Skor", "Akurasi", "Presisi", "*Recall*", "Skor F1", "ROC AUC", "Mean BBox IoU", "BBox MAE"],
        [
            ["Validasi", "`1.200`", "`0,52`", "`99,58%`", "`99,34%`", "`99,83%`", "`0,9958`", "`0,9990`", "`0,8078`", "`0,0374`"],
            ["Uji (*Test*)", "`1.200`", "`0,52`", "**`99,50%`**", "**`99,50%`**", "**`99,50%`**", "**`0,9950`**", "**`0,9999`**", "**`0,8021`**", "**`0,0384`**"],
        ],
        col_widths_cm=[2.3, 1.4, 1.3, 1.3, 1.3, 1.3, 1.3, 1.3, 1.4, 1.1],
        font_size=8.8,
        alignments=["left"] + ["center"] * 9,
    )

    rb.para(
        "Selain akurasi pemilahan wajah vs latar non-wajah sebesar `99,50%`, keluaran regresi kotak pembatas "
        "`[cx, cy, w, h]` mencapai rata-rata *Intersection over Union* (IoU) sebesar `0,8021` dengan *Mean Absolute "
        "Error* (MAE) koordinat ternormalisasi hanya `0,0384`, sehingga cukup presisi untuk menggerakkan evaluasi "
        "perubahan posisi/skala pada *Liveness* L1. Selisih absolut maksimum keluaran Keras terhadap `detector."
        "tflite` tercatat sebesar `1,192 × 10⁻⁷`.",
    )

    # =========================================================================
    # 5.4 PENGUJIAN PERANGKAT LUNAK
    # =========================================================================
    rb.h2("5.4 Pengujian Perangkat Lunak")

    rb.h3("5.4.1 Hasil Pengujian Otomatis Lintas Subsistem")
    rb.para(
        "Penjaminan mutu dilaksanakan secara berlapis melalui analisis statis, pengujian unit (*unit testing*), "
        "pengujian paritas numerik lintas bahasa, dan pengujian fitur HTTP/basis data (*feature testing*) di "
        "ketiga direktori *monorepo*. Rekapitulasi hasil eksekusi aktual pada lingkungan verifikasi akhir disajikan "
        "pada Tabel 15.",
    )

    rb.add_academic_table(
        "Rekapitulasi Hasil Eksekusi Rangkaian Pengujian Otomatis SIAKAR",
        ["Subsistem & Perintah Eksekusi", "Cakupan Berkas & Modul Uji", "Hasil Aktual", "Status"],
        [
            [
                "*Backend* & Web Admin\n`php artisan test` (`admin/`)",
                "Unit *test* (`GeofenceServiceTest`, `FaceMatchServiceTest`, `AttendanceStatusUnitTest`) serta *Feature test* (`DatabaseSchemaAndSeederTest`, `DemoDataSeederTest`, `AuthTest`, `AttendanceTest`, `LeaveAndApprovalTest`, `AdminMasterCrudTest`, `AdminOperationalAndReportTest`, `DashboardTest`).",
                "**50 *tests passed***\n(**847 *assertions***,\n`0` *failed*)",
                "**LULUS 100%**",
            ],
            [
                "Analisis Statis *Mobile*\n`flutter analyze` (`mobile/`)",
                "Pemeriksaan tipe ketat Dart, aturan *lint*, kepatuhan impor antar-lapisan *Clean Architecture*, dan kelengkapan *null-safety*.",
                "**0 temuan**\n(`No issues found!`)",
                "**LULUS 100%**",
            ],
            [
                "Unit & Paritas *Mobile*\n`flutter test` (`mobile/`)",
                "`auth_cubit_test`, `m3_ml_parity_test` (5 sampel *golden* 112×112 identik 100%), `m4_m5_camera_permission_and_face_enrollment_test`, `m6_attendance_checkin_checkout_test`, `m7_beranda_history_profile_test`, `m8_detector_and_liveness_test` (64×64 & *Liveness* L1), `m9_leave_and_approval_cubit_test`.",
                "**44 *passed***,\n`2` *skipped* (*native* DLL host Windows),\n`0` *failed*",
                "**LULUS 100%**",
            ],
            [
                "*Pipeline* AI Python\n`pytest -v` (`ml/`)",
                "`test_preprocess.py` (9 uji kontrak `D-32`), `test_split_and_prepare.py`, `test_baseline_and_metrics.py`, `test_embedding_cnn_and_benchmark.py`, `test_detector_pipeline.py`, `test_train_eval_export_pipeline.py`.",
                "**22 *passed***,\n`0` *failed*",
                "**LULUS 100%**",
            ],
        ],
        col_widths_cm=[3.4, 5.7, 2.8, 2.1],
        font_size=9.1,
        alignments=["left", "left", "center", "center"],
    )

    rb.h3("5.4.2 Hasil User Acceptance Testing (UAT) Delapan Skenario Demo")
    rb.para(
        "Selain pengujian otomatis, dilakukan verifikasi penerimaan pengguna (*User Acceptance Testing*) mengikuti "
        "delapan skenario sukses akhir pada `PRD.md` §8 dan panduan `DEMO_CHECKLIST.md` dengan menghubungkan "
        "perangkat fisik Android **Samsung SM-A256E** (Galaxy A25 5G) ke peladen Laravel lokal melalui jaringan "
        "Wi-Fi yang sama (`--dart-define=API_BASE_URL=...`). Ringkasan hasil UAT disajikan pada Tabel 16.",
    )

    rb.add_academic_table(
        "Hasil *User Acceptance Testing* (UAT) Delapan Skenario Demo pada Perangkat Samsung `SM-A256E`",
        ["No", "Skenario Uji (`PRD.md` §8)", "Langkah Pengujian Ringkas", "Hasil Pengamatan Aktual", "Status"],
        [
            ["1", "Admin *login* web, tinjau master, dasbor & jadwal", "Masuk ke `/admin/login` sebagai `admin`, periksa Dasbor KPI, grafik 14 hari kerja, data karyawan, *shift*, jadwal, dan lokasi kantor.", "Dasbor merender 4 KPI & grafik tren *offline* dengan tepat; seluruh menu master dan jadwal tampil responsif.", "**Diterima**"],
            ["2", "Karyawan *login* & registrasi wajah (3–5 foto oval)", "Masuk sebagai `karyawan1` di Samsung `SM-A256E`, arahkan ke dinding (uji tolak non-wajah), lalu ambil 3 sampel wajah di dalam oval dan simpan.", "Bingkai tanpa wajah ditolak detektor (`FACE_NOT_IN_OVAL`); 3 foto wajah valid berhasil dienkripsi ke `data_wajah` (`201`) dan membuka tombol Absen.", "**Diterima**"],
            ["3", "Absen masuk berhasil (`hadir` / `terlambat`)", "Pastikan koordinat kantor mencakup ruang uji, tekan Absen Masuk, selesaikan langkah *Liveness* `1/2` dan gerakan `2/2`.", "Status `HADIR` / `TERLAMBAT` ditentukan waktu *server* WIB, skor kemiripan ≥ `0,2167` tampil, dan Beranda langsung tersinkronisasi.", "**Diterima**"],
            ["4", "Absen masuk di luar radius → ditolak", "Atur lokasi kantor ke titik jauh (*Kantor Regional Surabaya*), lalu lakukan presensi dari perangkat fisik.", "Permintaan ditolak oleh *server* dengan HTTP 422 `OUT_OF_RADIUS` beserta informasi jarak Haversine terukur; tidak ada baris tersimpan.", "**Diterima**"],
            ["5", "Wajah berbeda → ditolak (`FACE_MISMATCH`)", "Pada akun `karyawan1` yang telah terdaftar wajah Anggota A, minta Anggota B menghadap kamera dan menyelesaikan *Liveness* L1.", "Permintaan ditolak oleh `FaceMatchService` dengan HTTP 422 `FACE_MISMATCH` karena skor kosinus berada di bawah ambang `0,2167`.", "**Diterima**"],
            ["6", "Pengajuan izin karyawan & persetujuan atasan", "`karyawan1` mengajukan izin tanggal mendatang (`menunggu`), lalu `atasan` membuka tab Persetujuan dan menekan Setujui.", "Status berubah menjadi `DISETUJUI` dan baris status izin otomatis tercatat pada tabel `absensi` serta muncul pada Rekap Tim.", "**Diterima**"],
            ["7", "Admin memantau koreksi, rekap & unduh CSV", "Admin memeriksa absensi hari ini di `/admin/absensi`, menyaring periode di `/admin/laporan`, dan menekan Ekspor CSV.", "Rekap jumlah Hadir, Terlambat, Izin, Sakit, Cuti, dan Alpa akurat; berkas `.csv` berhasil diunduh dengan struktur kolom valid.", "**Diterima**"],
            ["8", "Pemaparan evaluasi AI, *baseline* & keterbatasan", "Meninjau artefak `ml/reports/analysis.md`, kurva ROC/EER, metrik detektor, paritas SHA-256, dan analisis *domain gap*.", "Empat unsur wajib (konsep, kode, hasil kuantitatif, analisis keterbatasan) terdokumentasi lengkap dan konsisten.", "**Diterima**"],
        ],
        col_widths_cm=[0.8, 3.0, 4.1, 4.3, 1.8],
        font_size=8.9,
        alignments=["center", "left", "left", "left", "center"],
    )


def build_bab_6(rb: AcademicReportBuilder):
    rb.chapter("BAB VI", "PENUTUP", restart_page_one=False)

    rb.h2("6.1 Kesimpulan")
    rb.para(
        "Berdasarkan seluruh rangkaian perencanaan manajemen proyek, perancangan sistem, pelatihan model kecerdasan "
        "buatan dari nol, implementasi kode, serta pengujian berlapis yang telah dilaksanakan pada proyek SIAKAR, "
        "dapat ditarik empat kesimpulan utama yang menjawab rumusan masalah:",
    )
    rb.numbered_list([
        "**Keberhasilan Tata Kelola Proyek Lintas Disiplin:** Pengelolaan proyek selama empat minggu melalui "
        "struktur *monorepo* terpadu, dekomposisi WBS `T-101` s.d. `T-408` yang menempatkan *pipeline* AI pada "
        "jalur kritis awal, serta penegakan dokumen keputusan tunggal `DECISIONS.md` berhasil mengantarkan seluruh "
        "kebutuhan bisnis (`BR-01`–`BR-07`) serta fitur *Must* dan *Should* selesai 100% tepat waktu tanpa konflik "
        "kontrak antar-subsistem.",
        "**Kinerja Model Biometrik dari Nol dan Paritas Lintas Bahasa:** Model CNN *embedding* 128-d berkepala "
        "*CosFace* (`siakar_embedding.tflite`, `4,57 MB`) yang dilatih murni dari nol pada 72.000 citra sintetis "
        "DigiFace-1M mencapai **EER uji `0,1080`**, **ROC AUC `0,9588`**, **akurasi verifikasi `89,30%`**, dan "
        "**akurasi klasifikasi Top-1 `80,94%`** pada ambang validasi `0,2167`, mengungguli jauh *baseline* klasik "
        "`HOG` (EER `0,4210`), `LBP` (EER `0,4710`), dan `HOG+LBP` (EER `0,4350`). Model detektor wajah oval "
        "`detector.tflite` (`1,13 MB`, ambang `0,52`) mencapai **skor F1 uji `0,9950`** dan **ROC AUC `0,9999`**, "
        "dengan paritas numerik praproses `D-32` identik 100% antara Python dan Dart.",
        "**Keandalan Arsitektur Otoritatif dan Keamanan Berlapis:** Penggabungan inferensi TFLite *on-device*, "
        "*Liveness* L1 *challenge-response*, dan deteksi `isMocked` pada aplikasi Flutter (*Clean Architecture* + "
        "Cubit) dengan validasi otoritatif di *backend* Laravel (`EnsureDeviceBound`, *geofencing* Haversine, "
        "enkripsi *embedding* `Crypt`, penyimpanan foto privat, transaksi persetujuan izin atomik, serta panel "
        "Web Admin Blade berdasbor KPI *offline*) efektif mencegah penitipan absen, presensi di luar lokasi, "
        "maupun ketidaksinkronan data izin.",
        "**Verifikasi Kualitas Menyeluruh:** Ketahanan fungsional dan regresi perangkat lunak telah dibuktikan "
        "secara objektif melalui **50 pengujian otomatis PHPUnit** (847 *assertions*), **44 pengujian unit/paritas "
        "Flutter** (`0` temuan analisis statis), **22 pengujian Pytest**, serta keberhasilan seluruh **8 skenario "
        "UAT** pada perangkat fisik Android Samsung `SM-A256E`.",
    ])

    rb.h2("6.2 Keterbatasan Sistem")
    rb.para(
        "Sebagai wujud integritas ilmiah rekayasa perangkat lunak dan kecerdasan buatan, sejumlah keterbatasan "
        "teknis pada purwarupa SIAKAR saat ini perlu dicatat secara terang:",
    )
    rb.numbered_list([
        "**Selisih Domain Citra Sintetis ke Kamera Nyata (*Synthetic-to-Real Domain Gap*):** Karena aturan proyek "
        "mewajibkan pelatihan 100% menggunakan dataset render 3D sintetis DigiFace-1M tanpa bobot pralatih dan "
        "tanpa data wajah manusia nyata (`D-20`, `D-40`), metrik EER `0,1080` hanya berlaku pada distribusi uji "
        "sintetis. Pada kamera depan ponsel nyata, perbedaan karakteristik optik lensa, derau sensor pada ruangan "
        "redup, serta pencahayaan belakang (*backlight*) dapat menurunkan skor kemiripan kosinus secara bermakna.",
        "**Batas Keamanan *Liveness Detection* Level 1:** Mekanisme *challenge-response* berbasis perubahan "
        "koordinat kotak detektor antar-*frame* efektif menolak foto cetak diam sederhana, namun belum dirancang "
        "untuk menahan serangan presentasi canggih seperti pemutaran ulang rekaman video (*video replay attack*) "
        "pada layar resolusi tinggi atau penggunaan topeng tiga dimensi.",
        "**Ketergantungan Koneksi Daring dan Lingkup Platform Tunggal:** Sistem membutuhkan koneksi jaringan aktif "
        "ke peladen saat melakukan presensi (*online-only*) agar waktu *server* dan keputusan *geofencing* dapat "
        "diverifikasi seketika, serta saat ini baru dikemas dan diuji untuk sistem operasi Android.",
        "**Ekstraksi *Embedding* di Sisi Klien dan Batas Deteksi *Mock GPS* pada Perangkat *Root*:** Meskipun "
        "telah dimitigasi dengan pengikatan `X-Device-Id`, *rate limiting*, dan kewajiban unggah foto bukti, klien "
        "yang dimodifikasi secara ekstrem pada perangkat yang telah di-*root* (*Xposed/Frida*) secara teoretis "
        "masih dapat memanipulasi penyuntikan lokasi tingkat *kernel* maupun muatan *request* sebelum tanda tangan "
        "*Play Integrity API* diterapkan.",
    ])

    rb.h2("6.3 Saran Pengembangan Lanjutan")
    rb.para(
        "Untuk meningkatkan kesiapan produksi (*production readiness*) SIAKAR pada siklus pengembangan masa depan, "
        "direkomendasikan lima langkah pengembangan lanjutan berikut:",
    )
    rb.numbered_list([
        "**Adaptasi Domain Citra Nyata Berizin dan *Liveness* Level 2 Pasif:** Melakukan penyetelan lanjut "
        "(*domain adaptation / fine-tuning*) menggunakan dataset wajah nyata yang memiliki persetujuan etis/hukum "
        "pelindungan data pribadi, disertai penambahan jaringan *anti-spoofing* pasif penganalisis pantulan "
        "spektral layar (*moiré pattern*) dan deteksi kedipan mata mikro (*Liveness* L2).",
        "**Integrasi *Play Integrity API* dan *Push Notification*:** Menambahkan atestasi integritas perangkat "
        "keras Google *Play Integrity* untuk menutup celah perangkat *root*, serta mengintegrasikan *Firebase "
        "Cloud Messaging* (FCM) guna mengirim pemberitahuan instan kepada Atasan saat ada pengajuan izin baru.",
        "**Mode Antrean Luring Terenkripsi (*Signed Offline Queue*):** Menyediakan penyimpanan sementara lokal "
        "terenkripsi yang disertai cap waktu perangkat keras monotonik dan tanda tangan kriptografis bagi "
        "karyawan lapangan di wilayah sinyal lemah untuk disinkronkan saat koneksi pulih.",
        "**Tabel *Audit Trail* Khusus dan Ekspor Laporan Multi-Format:** Memisahkan pencatatan koreksi absensi "
        "admin ke tabel riwayat audit tersendiri (menyimpan nilai sebelum, nilai sesudah, pelaku admin, dan stempel "
        "waktu) serta menambahkan dukungan ekspor laporan resmi berformat XLSX dan PDF bertanda tangan elektronik.",
        "**Integrasi Modul Lembur dan Penggajian (*Payroll*):** Menghubungkan rekapitulasi jam hadir, "
        "keterlambatan, serta kuota cuti tahunan langsung ke sistem perhitungan tunjangan kehadiran dan lembur.",
    ])


def build_bibliography_and_appendices(rb: AcademicReportBuilder):
    # =========================================================================
    # SECTION 9: DAFTAR PUSTAKA (FORMAT IEEE KONSISTEN)
    # =========================================================================
    rb.unnumbered_major_section("DAFTAR PUSTAKA")

    refs = [
        '[1] Project Management Institute, *A Guide to the Project Management Body of Knowledge (PMBOK Guide)*, 7th ed. Newtown Square, PA, USA: Project Management Institute, 2021.',
        '[2] R. S. Pressman and B. R. Maxim, *Software Engineering: A Practitioner\'s Approach*, 9th ed. New York, NY, USA: McGraw-Hill Education, 2020.',
        '[3] J. P. Snyder, *Map Projections—A Working Manual*, U.S. Geological Survey Professional Paper 1395. Washington, DC, USA: U.S. Government Printing Office, 1987.',
        '[4] N. Dalal and B. Triggs, "Histograms of oriented gradients for human detection," in *Proc. IEEE Computer Society Conf. Computer Vision and Pattern Recognition (CVPR)*, San Diego, CA, USA, Jun. 2005, vol. 1, pp. 886–893, doi: 10.1109/CVPR.2005.177.',
        '[5] T. Ojala, M. Pietikäinen, and T. Mäenpää, "Multiresolution gray-scale and rotation invariant texture classification with local binary patterns," *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 24, no. 7, pp. 971–987, Jul. 2002, doi: 10.1109/TPAMI.2002.1017623.',
        '[6] H. Wang *et al.*, "CosFace: Large margin cosine loss for deep face recognition," in *Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR)*, Salt Lake City, UT, USA, Jun. 2018, pp. 5265–5274, doi: 10.1109/CVPR.2018.00552.',
        '[7] Taylor Otwell and Laravel Contributors, "Laravel 11.x Official Documentation & Laravel Sanctum," Laravel LLC, 2026. [Online]. Available: https://laravel.com/docs.',
        '[8] Google Flutter Team, "Flutter Architectural Overview & Dart Language Specification," Google LLC, 2026. [Online]. Available: https://docs.flutter.dev.',
        '[9] M. Abadi *et al.*, "TensorFlow: Large-scale machine learning on heterogeneous distributed systems," and "LiteRT / TensorFlow Lite On-Device Inference Documentation," 2016–2026. [Online]. Available: https://www.tensorflow.org/lite.',
        '[10] F. Angelov, "Bloc & Cubit State Management Library Documentation for Dart and Flutter," 2026. [Online]. Available: https://bloclibrary.dev.',
        '[11] G. Bae, M. de La Gorce, T. Baltrušaitis, C. Hewitt, D. Chen, J. Valentin, R. Cipolla, and J. Shen, "DigiFace-1M: 1 million digital face images for face recognition," in *Proc. IEEE/CVF Winter Conf. Applications of Computer Vision (WACV)*, Waikoloa, HI, USA, Jan. 2023, pp. 3526–3535, doi: 10.1109/WACV56688.2023.00352.',
    ]
    for ref in refs:
        p = rb.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        rb.add_rich_runs(p, ref, size=11.5)

    # =========================================================================
    # SECTION 10: LAMPIRAN
    # =========================================================================
    rb.unnumbered_major_section("LAMPIRAN")

    # --- Lampiran A
    rb.h2("Lampiran A — Tautan Repositori GitHub dan Struktur Direktori Monorepo")
    rb.para(
        "Seluruh kode sumber aplikasi *mobile* Flutter, *backend* Laravel API dan Panel Web Admin Blade, skrip "
        "pelatihan serta evaluasi model AI Python, skrip pembangkit diagram, dan dokumen *project-kit* SIAKAR "
        "tersimpan dalam satu repositori Git terpadu pada tautan berikut:",
    )
    rb.add_code_block(
        "Repositori GitHub Resmi Proyek SIAKAR:\n"
        "https://github.com/irwanafandi8/SIAKAR\n\n"
        "SIAKAR/\n"
        "├── AGENTS.md                        # Aturan tata kelola kerja & kontrak proyek\n"
        "├── README.md                        # Panduan cepat eksekusi lintas subsistem\n"
        "├── admin/                           # Backend Laravel (REST API /api/v1 + Web Blade) & MySQL\n"
        "│   ├── app/Http/Controllers/        # Api/V1/*Controller & Admin/*Controller (termasuk Dashboard)\n"
        "│   ├── app/Services/                # AttendanceService, FaceMatchService, GeofenceService, LeaveService\n"
        "│   ├── config/face.php              # Konfigurasi ambang kemiripan 0.2167\n"
        "│   ├── database/{migrations,seeders}# 12 migrasi tabel, DatabaseSeeder & DemoDataSeeder\n"
        "│   ├── resources/views/             # Layout, komponen, dan halaman Blade Tailwind\n"
        "│   └── tests/{Unit,Feature}/        # 50 pengujian otomatis PHPUnit (847 assertions)\n"
        "├── mobile/                          # Aplikasi Android Flutter (Clean Architecture + Cubit)\n"
        "│   ├── assets/models/               # siakar_embedding.tflite, detector.tflite, *.json\n"
        "│   ├── lib/core/{ml,device,network} # PreprocessService (D-32), Detector, Embedding, Liveness, GPS\n"
        "│   ├── lib/features/                # auth, face_enrollment, attendance, leave, approval\n"
        "│   └── test/                        # 44 pengujian unit & paritas golden vectors\n"
        "├── ml/                              # Pipeline Machine Learning Python/TensorFlow lokal\n"
        "│   ├── configs/                     # embedding.yaml & detector.yaml\n"
        "│   ├── src/siakar_ml/               # preprocess, models, train_*, evaluate, export_tflite\n"
        "│   ├── artifacts/                   # Model .keras/.tflite, threshold.json, golden vectors\n"
        "│   ├── reports/                     # CSV metrik, grafik ROC/EER/kurva latih, analysis.md\n"
        "│   └── tests/                       # 22 pengujian otomatis pytest\n"
        "└── docs/                            # Dokumen project-kit, 12 diagram PNG/SVG, & Laporan Akhir",
        title="Struktur Direktori Monorepo SIAKAR",
    )

    # --- Lampiran B
    rb.h2("Lampiran B — Akun Seeder Demo dan Perintah Menjalankan Sistem")
    rb.para(
        "Daftar akun bawaan (`DatabaseSeeder` dan `DemoDataSeeder`) untuk keperluan pengujian maupun demonstrasi "
        "sistem dirangkum pada Tabel 17, diikuti urutan perintah terminal untuk menyalakan seluruh layanan.",
    )

    rb.add_academic_table(
        "Daftar Akun Pengguna Bawaan *Seeder* Sistem SIAKAR",
        ["Username", "Kata Sandi", "Nama Pegawai & NIK", "Peran (`role`)", "Kegunaan Operasional & Demonstrasi"],
        [
            ["`admin`", "`password123`", "Budi Santoso (`ADM-001`)", "`admin`", "Akses penuh Panel Web Admin (`/admin/login`): dasbor, master, koreksi absensi, ekspor CSV."],
            ["`atasan`", "`password123`", "Ahmad Fauzi (`ATS-001`)", "`atasan`", "Login aplikasi *mobile*: presensi pribadi, menyetujui/menolak izin bawahan, dan rekap tim."],
            ["`karyawan1`", "`password123`", "Siti Rahmawati (`KRY-001`)", "`karyawan`", "Akun utama demo *mobile* (memiliki riwayat 6 hari lampau, belum absen hari ini): registrasi wajah, *check-in*/*out*, ajukan izin."],
            ["`karyawan2`", "`password123`", "Rizky Pratama (`KRY-002`)", "`karyawan`", "Akun cadangan demo *mobile* (bersih pada tanggal hari ini)."],
            ["`dewi.lestari` s.d.\n`nugroho.adiputra`", "`password123`", "12 Pegawai Fiktif (`KRY-003` s.d. `KRY-014`)", "`karyawan`", "Data realistis `DemoDataSeeder` (21 hari riwayat absensi, 3 lupa *checkout*, dan 3 izin `menunggu`)."],
        ],
        col_widths_cm=[2.6, 2.1, 3.3, 1.8, 4.2],
        font_size=9.1,
    )

    rb.add_code_block(
        "# 1. Persiapan Backend Laravel, Migrasi, Seeder Demo Realistis & Server Lokal\n"
        "cd admin\n"
        "cp .env.example .env\n"
        "composer install && php artisan key:generate\n"
        "php artisan migrate:fresh --seed\n"
        "php artisan db:seed --class=DemoDataSeeder\n"
        "php artisan config:clear && npm install && npm run build\n"
        "php artisan serve --host=0.0.0.0 --port=8000\n\n"
        "# 2. Menjalankan Aplikasi Mobile pada Ponsel Fisik Android (Wi-Fi yang sama)\n"
        "cd ../mobile\n"
        "flutter pub get\n"
        "flutter run --dart-define=API_BASE_URL=http://<IP_LAPTOP>:8000/api/v1\n\n"
        "# 3. Menjalankan Seluruh Rangkaian Verifikasi Otomatis\n"
        "cd ../admin  && php artisan test\n"
        "cd ../mobile && flutter analyze && flutter test\n"
        "cd ../ml     && .\\.venv\\Scripts\\python.exe -m pytest -v",
        title="Perintah Eksekusi Operasional & Pengujian Otomatis Lintas Subsistem",
    )

    # --- Lampiran C
    rb.h2("Lampiran C — Dokumentasi Keluaran Terminal Pengujian Otomatis")
    rb.para(
        "Ruang di bawah ini disediakan untuk melampirkan tangkapan layar keluaran eksekusi terminal aktual dari "
        "ketiga rangkaian pengujian otomatis (`php artisan test`, `flutter analyze` & `flutter test`, serta "
        "`pytest -v`).",
    )

    rb.add_placeholder_figure(
        "TANGKAPAN LAYAR OUTPUT TERMINAL TEST SUITE (PHPUNIT, FLUTTER TEST & PYTEST)",
        "Tempelkan tangkapan layar jendela PowerShell / Terminal yang menunjukkan kelulusan 50 tests PHPUnit (847 assertions), "
        "flutter analyze (No issues found!), flutter test (44 passed), dan pytest -v (22 passed).",
        "Dokumentasi Tangkapan Layar Keluaran Terminal Rangkaian Pengujian Otomatis SIAKAR",
        height_hint_lines=5,
    )
