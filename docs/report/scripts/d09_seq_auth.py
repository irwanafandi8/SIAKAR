"""09 - Sequence Diagram Autentikasi dan Pengikatan Perangkat (X-Device-Id / DEVICE_MISMATCH)."""
from svglib import GREY
from seqlib import SeqDiagram


def build(out):
    W, H = 1900, 1460
    participants = [
        ("actor", "Karyawan / Atasan", True, 120),
        ("cubit", ":LoginPage /\nAuthCubit", False, 405),
        ("client", ":ApiClient &\nSecureStorage", False, 720),
        ("mw", ":EnsureDeviceBound\n(Middleware)", False, 1055),
        ("ctrl", ":AuthController\n(API V1)", False, 1385),
        ("db", ":Pengguna &\nSanctum Token", False, 1720),
    ]
    sd = SeqDiagram(
        W, H,
        "Sequence Diagram — Autentikasi & Pengikatan Perangkat (Device Binding)",
        "Mencakup POST /api/v1/auth/login (pengikatan perdana & penolakan DEVICE_MISMATCH) serta validasi header X-Device-Id pada request berikutnya",
        participants,
        top_y=98,
        bottom_y=1385,
    )

    # Banner Tahap 1
    sd.section_banner(222, "TAHAP 1 — LOGIN & PENGIKATAN PERANGKAT (POST /api/v1/auth/login)")

    sd.activate("actor", 252, 995, fill="#FDEBD3")
    sd.activate("cubit", 260, 990)
    sd.activate("client", 295, 965)
    sd.activate("ctrl", 380, 915, fill="#E3F3E7")
    sd.activate("db", 415, 455, fill="#EFE8F8")

    sd.msg("actor", "cubit", 268, "1: input(username, password) & tekan Masuk")
    sd.msg("cubit", "client", 304, "2: login(username, password)")
    sd.self_msg("client", 332, "3: baca / buat device_id di SecureStorage", h=26)
    sd.msg("client", "ctrl", 386, "4: POST /api/v1/auth/login {username, password, device_id}")
    sd.msg("ctrl", "db", 422, "5: where(username)->with('karyawan')->first()")
    sd.msg("db", "ctrl", 450, "data pengguna, status_aktif, pengguna.device_id", ret=True)
    sd.self_msg("ctrl", 476, "6: Hash::check(password, password_hash)", h=26)

    # Combined Fragment alt: 3 cabang hasil login
    sd.fragment(
        "alt", "actor", "db", 522, 985,
        [
            (522, "[password salah ATAU karyawan.status_aktif == false]"),
            (634, "[pengguna.device_id != null DAN pengguna.device_id != device_id]"),
            (748, "[kredensial valid DAN perangkat cocok / belum terikat]"),
        ],
        pad=52,
    )

    # Cabang 1: Kredensial salah
    sd.msg("ctrl", "client", 564, "HTTP 401 {code: INVALID_CREDENTIALS}", ret=True)
    sd.msg("client", "cubit", 592, "AuthFailure('Username atau password salah')", ret=True)
    sd.msg("cubit", "actor", 618, "tampilkan pesan gagal login", ret=True)

    # Cabang 2: Perangkat berbeda (DEVICE_MISMATCH)
    sd.msg("ctrl", "client", 676, "HTTP 403 {code: DEVICE_MISMATCH}", ret=True)
    sd.msg("client", "cubit", 704, "DeviceMismatchFailure", ret=True)
    sd.msg("cubit", "actor", 730, "tampilkan peringatan perangkat terikat ke ponsel lain", ret=True)

    # Cabang 3: Sukses + opt bind perdana
    sd.fragment("opt", "ctrl", "db", 774, 844, [(774, "[pengguna.device_id == null]")], pad=34)
    sd.activate("db", 808, 838, fill="#EFE8F8")
    sd.msg("ctrl", "db", 814, "7: UPDATE pengguna SET device_id, last_login")
    sd.msg("db", "ctrl", 834, "perangkat terikat", ret=True)

    sd.activate("db", 850, 885, fill="#EFE8F8")
    sd.msg("ctrl", "db", 858, "8: createToken('mobile-token')")
    sd.msg("db", "ctrl", 880, "plainTextToken (personal_access_tokens)", ret=True)
    sd.msg("ctrl", "client", 908, "HTTP 200 {token, user, face_enrolled}", ret=True)
    sd.self_msg("client", 924, "9: simpan token & device_id di SecureStorage", h=24)
    sd.msg("client", "cubit", 960, "AuthSuccess(user)", ret=True)
    sd.msg("cubit", "actor", 978, "arahkan ke halaman Beranda", ret=True)

    # Banner Tahap 2
    sd.section_banner(1030, "TAHAP 2 — VALIDASI MIDDLEWARE EnsureDeviceBound PADA REQUEST BERIKUTNYA")

    sd.activate("actor", 1062, 1365, fill="#FDEBD3")
    sd.activate("cubit", 1068, 1360)
    sd.activate("client", 1096, 1345)
    sd.activate("mw", 1126, 1325, fill="#FFF6DC")
    sd.activate("db", 1152, 1184, fill="#EFE8F8")

    sd.msg("actor", "cubit", 1074, "10: buka fitur terproteksi (mis. GET /me atau /attendance/today)")
    sd.msg("cubit", "client", 1102, "11: request API (Dio interceptor menyisipkan Bearer + X-Device-Id)")
    sd.msg("client", "mw", 1132, "12: GET /api/v1/me [Authorization: Bearer ..., X-Device-Id]")
    sd.msg("mw", "db", 1158, "13: cek token Sanctum & pengguna.device_id")
    sd.msg("db", "mw", 1180, "data pengguna terautentikasi", ret=True)

    sd.fragment(
        "alt", "cubit", "ctrl", 1200, 1355,
        [
            (1200, "[header X-Device-Id == pengguna.device_id]"),
            (1292, "[X-Device-Id berbeda / kosong]"),
        ],
        pad=42,
    )
    sd.activate("ctrl", 1226, 1260, fill="#E3F3E7")
    sd.msg("mw", "ctrl", 1232, "14: next($request) → me()")
    sd.msg("ctrl", "mw", 1254, "HTTP 200 ApiResponse(UserResource)", ret=True)
    sd.msg("mw", "client", 1272, "HTTP 200 OK {data: profil}", ret=True)
    sd.msg("client", "cubit", 1286, "tampilkan data ke UI", ret=True)

    sd.msg("mw", "client", 1320, "HTTP 403 {code: DEVICE_MISMATCH}", ret=True)
    sd.msg("client", "cubit", 1342, "paksa keluar / tampilkan blokir perangkat", ret=True)

    c = sd.render()
    c.text(W / 2, H - 24, "Simbol UML Sequence: Actor · Lifeline · Activation Bar · Synchronous Message (panah penuh) · Return Message (panah putus-putus) · Self-Message · Combined Fragment alt/opt.",
           size=12.5, anchor="middle", fill=GREY)
    c.save(out)
    return c
