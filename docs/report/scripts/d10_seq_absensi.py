"""10 - Sequence Diagram Absen Masuk (Check-In) dan Persetujuan Izin Atasan."""
from svglib import GREY
from seqlib import SeqDiagram


def build(out):
    W, H = 2080, 1660
    participants = [
        ("actor", "Karyawan / Atasan", True, 110),
        ("cubit", ":AttendanceCapture /\nApprovalCubit", False, 370),
        ("ml", ":TFLite Services &\nLocationService", False, 670),
        ("api", ":ApiClient\n(Dio Multipart)", False, 975),
        ("ctrl", ":Attendance / Approval\nController (API V1)", False, 1275),
        ("svc", ":AttendanceService /\nLeaveService", False, 1585),
        ("db", ":MySQL & Private\nStorage", False, 1890),
    ]
    sd = SeqDiagram(
        W, H,
        "Sequence Diagram — Absen Masuk (Check-In) & Persetujuan Izin Atasan",
        "Interaksi end-to-end antara Klien Mobile (TFLite + GPS) dan Otoritas Server Laravel (Haversine, Cosine Similarity ≥ 0,2167, Transaksi DB)",
        participants,
        top_y=98,
        bottom_y=1585,
    )

    # =========================================================================
    # BAGIAN A: ABSEN MASUK (CHECK-IN)
    # =========================================================================
    sd.section_banner(222, "BAGIAN A — ALUR ABSEN MASUK (POST /api/v1/attendance/check-in)")

    sd.activate("actor", 252, 965, fill="#FDEBD3")
    sd.activate("cubit", 258, 960)
    sd.activate("ml", 290, 442, fill="#EAF6EE")
    sd.activate("api", 468, 930)
    sd.activate("ctrl", 498, 908, fill="#E3F3E7")
    sd.activate("svc", 528, 888, fill="#FEF7EC")
    sd.activate("db", 558, 594, fill="#EFE8F8")

    sd.msg("actor", "cubit", 266, "1: tekan Absen Masuk & ikuti gerakan Liveness L1")
    sd.msg("cubit", "ml", 296, "2: getCurrentPosition() & verifikasi wajah kamera")
    sd.self_msg("ml", 322, "3: cek !isMocked, detector.tflite ≥ 0,52 & Liveness L1", h=26)
    sd.self_msg("ml", 374, "4: extractEmbedding(112×112) → vektor 128-d L2-norm", h=26)
    sd.msg("ml", "cubit", 432, "koordinat GPS + embedding[128] + liveness_passed + foto", ret=True)

    sd.msg("cubit", "api", 474, "5: submitAttendance(check-in, payload, photo)")
    sd.msg("api", "ctrl", 504, "6: POST /api/v1/attendance/check-in (+ X-Device-Id)")
    sd.msg("ctrl", "svc", 534, "7: checkIn(karyawan, validatedData, photo)")
    sd.msg("svc", "db", 564, "8: baca data_wajah aktif, hari_libur, jadwal & lokasi_kantor")
    sd.msg("db", "svc", 590, "jadwal shift, daftar lokasi, embedding terenkripsi", ret=True)
    sd.self_msg("svc", 614, "9: Haversine (d ≤ radius) & Cosine Similarity (s ≥ 0,2167)", h=26)

    sd.fragment(
        "alt", "actor", "db", 660, 955,
        [
            (660, "[d ≤ radius_meter DAN skor kemiripan s ≥ 0,2167]"),
            (826, "[di luar radius kantor ATAU skor kemiripan s < 0,2167]"),
        ],
        pad=46,
    )
    sd.activate("db", 692, 732, fill="#EFE8F8")
    sd.msg("svc", "db", 700, "10: INSERT absensi (hadir/terlambat) & simpan foto_masuk privat")
    sd.msg("db", "svc", 726, "id_absensi & path foto tersimpan", ret=True)
    sd.msg("svc", "ctrl", 752, "AttendanceResource (status, jam_masuk, skor_wajah)", ret=True)
    sd.msg("ctrl", "api", 776, "HTTP 201 Created {success: true, data}", ret=True)
    sd.msg("api", "cubit", 796, "AttendanceSubmissionResult", ret=True)
    sd.msg("cubit", "actor", 814, "tampilkan bukti Hadir / Terlambat & sinkronkan Beranda", ret=True)

    sd.msg("svc", "ctrl", 864, "lempar DomainException (OUT_OF_RADIUS / FACE_MISMATCH)", ret=True)
    sd.msg("ctrl", "api", 888, "HTTP 422 {code, distance_meter / similarity}", ret=True)
    sd.msg("api", "cubit", 912, "ServerFailure(pesan Bahasa Indonesia)", ret=True)
    sd.msg("cubit", "actor", 938, "tampilkan alasan penolakan ke pengguna", ret=True)

    # =========================================================================
    # BAGIAN B: PERSETUJUAN IZIN OLEH ATASAN
    # =========================================================================
    sd.section_banner(1002, "BAGIAN B — ALUR PERSETUJUAN IZIN ATASAN (POST /api/v1/approvals/{id}/approve | reject)")

    sd.activate("actor", 1034, 1565, fill="#FDEBD3")
    sd.activate("cubit", 1040, 1560)
    sd.activate("api", 1072, 1538)
    sd.activate("ctrl", 1102, 1516, fill="#E3F3E7")
    sd.activate("svc", 1132, 1494, fill="#FEF7EC")
    sd.activate("db", 1162, 1200, fill="#EFE8F8")

    sd.msg("actor", "cubit", 1048, "11: Atasan buka daftar Persetujuan & tekan Setujui / Tolak")
    sd.msg("cubit", "api", 1078, "12: approveLeave(idIzin) atau rejectLeave(idIzin)")
    sd.msg("api", "ctrl", 1108, "13: POST /api/v1/approvals/{id}/approve (atau /reject)")
    sd.msg("ctrl", "svc", 1138, "14: approve(atasan, idIzin) / reject(atasan, idIzin)")
    sd.msg("svc", "db", 1168, "15: find(idIzin) & validasi pemohon.id_atasan == atasan.id_karyawan")
    sd.msg("db", "svc", 1194, "data pengajuan_izin (status = menunggu)", ret=True)

    sd.fragment(
        "alt", "actor", "db", 1218, 1555,
        [
            (1218, "[tindakan == Setujui (approve)]"),
            (1402, "[tindakan == Tolak (reject)]"),
        ],
        pad=46,
    )
    sd.activate("db", 1252, 1296, fill="#EFE8F8")
    sd.msg("svc", "db", 1260, "16: DB::transaction: status='disetujui' + UPSERT absensi (izin/sakit/cuti)")
    sd.msg("db", "svc", 1290, "transaksi commit sukses", ret=True)
    sd.msg("svc", "ctrl", 1318, "LeaveResource (status = disetujui)", ret=True)
    sd.msg("ctrl", "api", 1342, "HTTP 200 OK {success: true, data}", ret=True)
    sd.msg("api", "cubit", 1364, "ApprovalSuccess", ret=True)
    sd.msg("cubit", "actor", 1386, "perbarui daftar izin & tampilkan status Disetujui", ret=True)

    sd.activate("db", 1434, 1468, fill="#EFE8F8")
    sd.msg("svc", "db", 1442, "17: UPDATE pengajuan_izin SET status='ditolak', id_penyetuju")
    sd.msg("db", "svc", 1464, "status diperbarui", ret=True)
    sd.msg("svc", "ctrl", 1488, "LeaveResource (status = ditolak)", ret=True)
    sd.msg("ctrl", "api", 1510, "HTTP 200 OK {success: true, data}", ret=True)
    sd.msg("api", "cubit", 1530, "ApprovalSuccess", ret=True)
    sd.msg("cubit", "actor", 1546, "perbarui daftar izin & tampilkan status Ditolak", ret=True)

    c = sd.render()
    c.text(W / 2, H - 24, "Seluruh pemeriksaan otoritatif (waktu Asia/Jakarta, geofencing Haversine, ambang cosine 0,2167, relasi id_atasan, dan transaksi DB) dieksekusi di sisi server.",
           size=12.5, anchor="middle", fill=GREY)
    c.save(out)
    return c
