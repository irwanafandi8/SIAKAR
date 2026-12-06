"""02 - Arsitektur Sistem Terintegrasi SIAKAR."""
from svglib import Canvas, GREY


def group(c, x, y, w, h, title, fill="#FBFDFB", tab="#E3F3E7"):
    c.rect(x, y, w, h, fill=fill, stroke="#7A8F80", sw=1.8, rx=10, dash="7 4")
    c.rect(x + 14, y - 14, 30 + len(title) * 8.2, 28, fill=tab, stroke="#7A8F80", sw=1.4, rx=6)
    c.text(x + 29, y + 5, title, size=14, bold=True)


def build(out):
    W, H = 1560, 1250
    c = Canvas(W, H, "Arsitektur Sistem Terintegrasi SIAKAR")
    c.add('<g transform="translate(0,70)">')

    # ---------------- Pipeline ML
    group(c, 30, 110, 370, 940, "Pipeline ML (Python / TensorFlow, lokal)", tab="#EFE8F8")
    ml_items = [
        ("Dataset sintetis\nDigiFace-1M (subset) + data non-wajah", 190),
        ("preprocess.py\n(kontrak praproses D-32)", 290),
        ("Pelatihan dari nol (Keras)\nCNN embedding 128-d + detektor 64×64", 390),
        ("Evaluasi: ROC/EER, baseline HOG/LBP\n→ threshold.json", 490),
        ("export_tflite.py + uji paritas\nKeras ↔ TFLite + golden vectors", 590),
    ]
    prev = None
    for txt, y in ml_items:
        s = c.box(215, y, txt, w=320, h=62, size=13, fill="#F7F3FC")
        if prev:
            c.arrow([prev.bot(), s.top()])
        prev = s
    art = c.box(215, 800, ["Artefak model (ml/artifacts)", "• siakar_embedding.tflite (128-d)", "• detector.tflite (64×64, ambang 0,52)",
                           "• preprocess.json · threshold.json (0,2167)", "• detector_threshold.json"],
                w=330, h=130, size=13, fill="#EFE8F8")
    c.arrow([prev.bot(), art.top()])

    # ---------------- Mobile
    group(c, 450, 110, 480, 940, "Mobile Flutter (Clean Architecture + Cubit)", tab="#E1ECFA")
    mob = []
    for txt, y, h in [
        ("Presentation: Page + Cubit (Auth, FaceEnrollment,\nAttendanceCapture, Today, History, Leave, Approval)", 190, 70),
        ("Domain: UseCase + Repository (interface)", 290, 52),
        ("Data: RepositoryImpl + RemoteDataSource\nApiClient (Dio + interceptor + pemetaan Failure)", 390, 66),
    ]:
        mob.append(c.box(690, y, txt, w=430, h=h, size=13, fill="#F4F8FD"))
    c.arrow([mob[0].bot(), mob[1].top()], head="aO", dash="5 3")
    c.arrow([mob[1].bot(), mob[2].top()], head="aO", dash="5 3")
    ml = c.box(690, 530, ["core/ml — TFLite on-device", "PreprocessService (crop oval, bilinear, [-1,1])",
                          "DetectorService · LivenessService L1", "EmbeddingService (siakar_embedding.tflite)"],
               w=430, h=104, size=13, fill="#EAF6EE")
    dev = c.box(690, 665, ["core/device", "LocationService (GPS + deteksi Mock GPS)", "PermissionService · kamera (camera)"],
                w=430, h=84, size=13, fill="#EAF6EE")
    sec = c.box(690, 770, ["FlutterSecureStorage: token Sanctum & device_id", "get_it (DI) · go_router · tema design tokens"],
                w=430, h=64, size=13, fill="#EAF6EE")
    assets = c.box(690, 905, ["assets/models/", "*.tflite · preprocess.json · threshold.json", "detector_threshold.json"],
                   w=430, h=84, size=13, fill="#FFF6DC")
    c.arrow([sec.bot(), assets.top()], head="aO", dash="5 3")

    # ---------------- Web Admin (atas kolom kanan)
    group(c, 990, 110, 400, 150, "Web Admin (Blade + Tailwind)", tab="#E3F3E7")
    web = c.box(1190, 195, ["Admin\\*Controller: CRUD master, jadwal,", "koreksi absensi, dasbor, laporan & ekspor CSV"],
                w=350, h=62, size=13, fill="#F1F7EF")

    # ---------------- Backend
    group(c, 990, 300, 400, 560, "Laravel REST API /api/v1 (Sanctum)", tab="#FDEBD3")
    b1 = c.box(1190, 390, ["Middleware: auth:sanctum · EnsureRole", "EnsureDeviceBound (X-Device-Id) · throttle"],
               w=350, h=62, size=13, fill="#FEF7EC")
    b2 = c.box(1190, 505, ["Controller API V1 + FormRequest", "Auth · Face · Attendance · Leave · Approval",
                           "(respons seragam lewat ApiResponse)"], w=350, h=80, size=13, fill="#FEF7EC")
    b3 = c.box(1190, 640, ["Service Layer", "AttendanceService · FaceMatchService (cosine ≥ 0,2167)",
                           "GeofenceService (Haversine) · LeaveService"], w=350, h=88, size=13, fill="#FEF7EC")
    b4 = c.box(1190, 775, ["Model Eloquent (12 tabel SIAKAR)", "Karyawan · Pengguna · DataWajah · Absensi · …"],
               w=350, h=62, size=13, fill="#FEF7EC")
    for a, b in [(b1, b2), (b2, b3), (b3, b4)]:
        c.arrow([a.bot(), b.top()])

    # ---------------- Penyimpanan
    group(c, 990, 920, 400, 130, "Penyimpanan", tab="#ECECF4")
    db = c.cylinder(1130, 990, ["MySQL", "siakar (12 tabel)"], w=140, h=76, size=13, fill="#F4F4FA")
    st = c.cylinder(1310, 990, ["Private Storage", "faces/ · attendance/"], w=140, h=76, size=13, fill="#F4F4FA")
    c.arrow([(1130, b4.b), (1130, db.t)], head="aF")
    c.arrow([(1310, b4.b), (1310, st.t)], head="aF")
    c.label(1130, 885, "Eloquent", size=12)
    c.label(1310, 885, "Storage::private", size=12)

    # ---------------- Aktor Admin
    c.stickman(1480, 140, "Admin HR", size=13, scale=0.9)
    c.arrow([(1440, web.cy - 8), web.right(-8)], head="aF")
    c.label(1415, web.cy - 40, "HTTPS (browser)\nsesi + CSRF", size=12)
    c.arrow([web.right(18), (1415, web.cy + 18), (1415, 990), (st.r, 990)], head="aF")
    c.label(1488, 560, "Eloquent +\nfoto privat\n(route ber-\notorisasi)", size=12)

    # ---------------- Mobile -> Backend
    c.arrow([(mob[2].r, 380), (b1.l, 380)], head="aF")
    c.arrow([(b1.l, 402), (mob[2].r, 402)], head="aF", dash="6 3")
    c.label(960, 345, "HTTPS JSON\nBearer + X-Device-Id", size=12)
    c.label(960, 438, "respons JSON\n(ApiResponse)", size=12)

    # ---------------- Artefak -> assets
    c.arrow([art.right(0), (425, 800), (425, 905), assets.left()], head="aF")
    c.label(425, 855, "salin artefak\n(tanpa bobot pretrained)", size=12)
    c.add('</g>')

    c.stickman(880, 62, "Karyawan / Atasan (ponsel Android)", size=13, scale=0.9)
    c.arrow([(880, 172), (880, 225)], head="aF")
    c.label(985, 200, "kamera, GPS, sentuh", size=12)
    c.text(W / 2, H - 22, "Garis penuh = pemanggilan/aliran data · garis putus-putus = dependensi atau respons · seluruh model dilatih dari nol dan berjalan on-device (TFLite).",
           size=12.5, anchor="middle", fill=GREY)
    c.save(out)
    return c
