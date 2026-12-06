"""12 - UML Class Diagram Arsitektur Backend Laravel & Mobile Flutter Clean Architecture."""
from svglib import Canvas, Shape, tw, INK, GREEN, GREY, LINE


def uml_package(c, x, y, w, h, name, fill="#FAFDFB", tab_fill="#E3F3E7"):
    tab_w = max(180, tw(name, 13, True) + 34)
    tab_h = 28
    c.rect(x, y, tab_w, tab_h, fill=tab_fill, stroke="#7A8F80", sw=1.6, rx=3)
    c.text(x + 14, y + 19, name, size=13, bold=True, fill=INK)
    c.rect(x, y + tab_h - 1, w, h - tab_h + 1, fill=fill, stroke="#7A8F80", sw=1.6, rx=4)


def uml_class(c, cx, top_y, name, attrs, methods, stereo=None, w=320, hdr_fill="#EEF4FB"):
    """Kotak UML Class 3 kompartemen: Header (+ stereotype opsional), Atribut, Operasi/Method."""
    lh = 18.5
    hdr_h = 44 if stereo else 30
    attr_h = max(22, len(attrs) * lh + 10)
    meth_h = max(22, len(methods) * lh + 10)
    h = hdr_h + attr_h + meth_h
    x0 = cx - w / 2

    c.rect(x0, top_y, w, h, fill="#FFFFFF", stroke=LINE, sw=1.7)
    c.rect(x0, top_y, w, hdr_h, fill=hdr_fill, stroke=LINE, sw=1.7)
    if stereo:
        c.text(cx, top_y + 16, f"«{stereo}»", size=11, italic=True, anchor="middle", fill="#1F4E8C")
        c.text(cx, top_y + 34, name, size=13, bold=True, italic=(stereo == "interface"), anchor="middle", fill=INK)
    else:
        c.text(cx, top_y + 20, name, size=13, bold=True, anchor="middle", fill=INK)

    y_attr = top_y + hdr_h
    c.line(x0, y_attr, x0 + w, y_attr, stroke=LINE, sw=1.4)
    for i, a in enumerate(attrs):
        c.text(x0 + 9, y_attr + 16 + i * lh, a, size=11.3, fill=INK)

    y_meth = y_attr + attr_h
    c.line(x0, y_meth, x0 + w, y_meth, stroke=LINE, sw=1.4)
    for i, m in enumerate(methods):
        c.text(x0 + 9, y_meth + 16 + i * lh, m, size=11.3, fill="#25304A")

    return Shape(cx, top_y + h / 2, w, h)


def mult(c, x, y, txt):
    c.label(x, y, txt, size=11, fill="#1E1E49", pad=2, bg="#FFFFFF")


def build(out):
    W, H = 2360, 1820
    c = Canvas(W, H, "UML Class Diagram — Arsitektur Backend Laravel & Mobile Flutter SIAKAR")
    c.text(W / 2, 58, "Notasi UML 2.5 Lengkap: Class 3 Kompartemen (+/-/#: visibilitas), «interface», Package, Multiplicity, Self-Association, Composition, Aggregation, Generalization, Realization & Dependency",
           size=13, anchor="middle", fill=GREY)

    # =========================================================================
    # SISI KIRI: BACKEND LARAVEL (x: 35 .. 1155)
    # =========================================================================
    uml_package(c, 35, 82, 1120, 340, "Backend::Http::Controllers (API V1 & Base)", fill="#FDFBF7", tab_fill="#FDEBD3")
    uml_package(c, 35, 442, 1120, 405, "Backend::Services (Business Logic & Biometrik)", fill="#FAFDFB", tab_fill="#E3F3E7")
    uml_package(c, 35, 868, 1120, 795, "Backend::Models (Eloquent Domain Entities)", fill="#F9FAFD", tab_fill="#E1ECFA")

    # Controllers + Base Controller (untuk Generalization/Inheritance)
    cls_base_ctrl = uml_class(c, 595, 120, "Controller", [
        "# middleware: array",
    ], [
        "+ callAction(method, params): Response",
    ], w=275, hdr_fill="#F3E8D2")

    cls_att_ctrl = uml_class(c, 225, 245, "AttendanceController", [
        "- attendanceService: AttendanceService",
    ], [
        "+ today(req: Request): JsonResponse",
        "+ checkIn(req: AttendanceCheckRequest): JsonResponse",
        "+ checkOut(req: AttendanceCheckRequest): JsonResponse",
        "+ history(req: AttendanceHistoryRequest): JsonResponse",
    ], w=345, hdr_fill="#FEF3E2")

    cls_face_ctrl = uml_class(c, 595, 255, "FaceController", [
        "- faceMatchService: FaceMatchService",
    ], [
        "+ status(req: Request): JsonResponse",
        "+ enroll(req: FaceEnrollRequest): JsonResponse",
    ], w=315, hdr_fill="#FEF3E2")

    cls_appr_ctrl = uml_class(c, 965, 245, "ApprovalController", [
        "- leaveService: LeaveService",
    ], [
        "+ index(req: Request): JsonResponse",
        "+ approve(req: Request, idIzin: int): JsonResponse",
        "+ reject(req: Request, idIzin: int): JsonResponse",
        "+ recap(req: TeamRecapRequest): JsonResponse",
    ], w=335, hdr_fill="#FEF3E2")

    # Generalization: Controllers --|> Controller
    c.arrow([cls_att_ctrl.top(60), (285, 222), (500, 222), cls_base_ctrl.bot(-95)], head="aT")
    c.arrow([cls_face_ctrl.top(), cls_base_ctrl.bot()], head="aT")
    c.arrow([cls_appr_ctrl.top(-60), (905, 222), (690, 222), cls_base_ctrl.bot(95)], head="aT")

    # Services
    cls_att_svc = uml_class(c, 240, 492, "AttendanceService", [
        "- faceMatchService: FaceMatchService",
        "- geofenceService: GeofenceService",
    ], [
        "+ getTodayInfo(k: Karyawan): array",
        "+ checkIn(k: Karyawan, data: array, photo): array",
        "+ checkOut(k: Karyawan, data: array, photo): array",
        "+ determineCheckInStatus(jam: string, tol: int): string",
        "- verifyFaceMatch(probe: array, face: DataWajah): float",
    ], w=365, hdr_fill="#E3F3E7")

    cls_face_svc = uml_class(c, 625, 492, "FaceMatchService", [
        "- threshold: float = 0.2167",
    ], [
        "+ validateEmbedding(vec: mixed): array",
        "+ averageAndNormalize(vecs: array): array",
        "+ cosineSimilarity(a: array, b: array): float",
        "+ isMatch(probe: array, ref: array): array",
        "+ encryptEmbedding(vec: array): string",
        "+ enroll(k: Karyawan, vecs: array, photo): void",
    ], w=330, hdr_fill="#E3F3E7")

    cls_geo_svc = uml_class(c, 625, 705, "GeofenceService", [
        "- earthRadiusMeters: float = 6371000.0",
    ], [
        "+ haversineDistance(lat1, lon1, lat2, lon2): float",
        "+ findNearestValidLocation(lat, lon): ?array",
        "+ validateGeofence(lat, lon): array",
    ], w=330, hdr_fill="#E3F3E7")

    cls_leave_svc = uml_class(c, 975, 515, "LeaveService", [
        "- timezone: string = 'Asia/Jakarta'",
    ], [
        "+ listLeaves(k: Karyawan, status: ?string): array",
        "+ createLeave(k: Karyawan, data: array, file): array",
        "+ listApprovals(atasan: Karyawan): array",
        "+ approve(atasan: Karyawan, idIzin: int): array",
        "+ reject(atasan: Karyawan, idIzin: int): array",
        "+ getTeamRecap(atasan: Karyawan, from, to): array",
    ], w=325, hdr_fill="#E3F3E7")

    # Dependencies: Controllers ..> Services & AttendanceService ..> FaceMatch/Geofence
    c.arrow([cls_att_ctrl.bot(), cls_att_svc.top()], head="aO", dash="6 4")
    c.arrow([cls_face_ctrl.bot(), (595, 492)], head="aO", dash="6 4")
    c.arrow([cls_appr_ctrl.bot(), cls_leave_svc.top()], head="aO", dash="6 4")
    c.arrow([cls_att_svc.right(-30), cls_face_svc.left(-30)], head="aO", dash="6 4")
    c.arrow([cls_att_svc.bot(110), (350, 760), cls_geo_svc.left()], head="aO", dash="6 4")

    # Models (Eloquent)
    cls_dept = uml_class(c, 205, 920, "Departemen", [
        "+ id_departemen: int",
        "+ nama_departemen: string",
    ], [
        "+ karyawan(): HasMany",
    ], w=280, hdr_fill="#E1ECFA")

    cls_wajah = uml_class(c, 205, 1110, "DataWajah", [
        "+ id_wajah: int",
        "- embedding: string",
        "+ foto_referensi: ?string",
        "+ aktif: bool",
    ], [
        "+ karyawan(): BelongsTo",
    ], w=280, hdr_fill="#E1ECFA")

    cls_izin = uml_class(c, 205, 1360, "PengajuanIzin", [
        "+ id_izin: int",
        "+ jenis: string",
        "+ tanggal_mulai: Carbon",
        "+ tanggal_selesai: Carbon",
        "+ status: string",
    ], [
        "+ karyawan(): BelongsTo",
        "+ penyetuju(): BelongsTo",
    ], w=280, hdr_fill="#E1ECFA")

    cls_kar = uml_class(c, 595, 1020, "Karyawan", [
        "+ id_karyawan: int",
        "+ nik: string",
        "+ nama: string",
        "+ id_departemen: ?int",
        "+ id_jabatan: ?int",
        "+ id_atasan: ?int",
        "+ status_aktif: bool",
    ], [
        "+ departemen(): BelongsTo",
        "+ atasan(): BelongsTo",
        "+ bawahan(): HasMany",
        "+ pengguna(): HasOne",
        "+ dataWajah(): HasOne",
        "+ absensi(): HasMany",
        "+ pengajuanIzin(): HasMany",
    ], w=305, hdr_fill="#D2E4FA")

    cls_pengguna = uml_class(c, 975, 920, "Pengguna", [
        "+ id_pengguna: int",
        "+ username: string",
        "- password_hash: string",
        "+ role: string",
        "+ device_id: ?string",
    ], [
        "+ getAuthPassword(): string",
        "+ isRole(role: string): bool",
        "+ karyawan(): BelongsTo",
    ], w=305, hdr_fill="#E1ECFA")

    cls_abs = uml_class(c, 615, 1385, "Absensi", [
        "+ id_absensi: int",
        "+ tanggal: Carbon",
        "+ jam_masuk: ?string",
        "+ jam_pulang: ?string",
        "+ skor_wajah: ?float",
        "+ status: string",
    ], [
        "+ karyawan(): BelongsTo",
        "+ shift(): BelongsTo",
        "+ lokasi(): BelongsTo",
    ], w=295, hdr_fill="#E1ECFA")

    cls_lok = uml_class(c, 985, 1385, "LokasiKantor", [
        "+ id_lokasi: int",
        "+ nama_lokasi: string",
        "+ latitude: float",
        "+ longitude: float",
        "+ radius_meter: int",
    ], [
        "+ absensi(): HasMany",
    ], w=290, hdr_fill="#E1ECFA")

    # Relasi antar Model Backend:
    # 1. Aggregation (diamond kosong aDo): Departemen (0..1) o-- (0..*) Karyawan
    c.arrow([(cls_dept.r, 985), (442, 985)], head=None, tail="aDo")
    mult(c, cls_dept.r + 28, 968, "0..1")
    mult(c, 422, 968, "0..*")

    # 2. Composition (diamond penuh aDf): Karyawan (1) *-- (0..*) DataWajah
    c.arrow([(cls_kar.l, 1175), (cls_wajah.r, 1175)], head=None, tail="aDf")
    mult(c, cls_kar.l - 22, 1158, "1")
    mult(c, cls_wajah.r + 24, 1158, "0..*")

    # 3. Composition (diamond penuh aDf): Karyawan (1) *-- (0..*) Absensi
    c.arrow([(595, cls_kar.b), (595, cls_abs.t)], head=None, tail="aDf")
    mult(c, 575, cls_kar.b + 18, "1")
    mult(c, 575, cls_abs.t - 16, "0..*")

    # 4. Composition: Karyawan (1) *-- (0..*) PengajuanIzin
    c.arrow([(470, cls_kar.b), (470, 1450), (cls_izin.r, 1450)], head=None, tail="aDf")
    mult(c, 492, cls_kar.b + 18, "1")
    mult(c, cls_izin.r + 26, 1432, "0..*")

    # 5. Association 1..0..1: Karyawan (0..1) --- (0..1) Pengguna
    c.line(cls_kar.r, 1055, 822, 1055)
    c.line(822, 1055, 822, 1005)
    c.line(822, 1005, cls_pengguna.l, 1005)
    mult(c, cls_kar.r + 24, 1038, "0..1")
    mult(c, cls_pengguna.l - 24, 988, "0..1")

    # 6. Self-Association pada Karyawan (atasan 0..1 <-- 0..* bawahan)
    c.poly([(700, cls_kar.t), (700, 955), (785, 955), (785, 1125), (cls_kar.r, 1125)], close=False)
    mult(c, 738, 940, "0..1 atasan")
    mult(c, 792, 1142, "0..* bawahan")

    # 7. Aggregation: LokasiKantor (0..1) o-- (0..*) Absensi
    c.arrow([(cls_lok.l, 1465), (cls_abs.r, 1465)], head=None, tail="aDo")
    mult(c, cls_lok.l - 26, 1448, "0..1")
    mult(c, cls_abs.r + 26, 1448, "0..*")

    # Dependencies Services ..> Models (di luar tab nama Package)
    c.arrow([(395, cls_att_svc.b), (395, 896)], head="aO", dash="6 4")
    c.arrow([(975, cls_leave_svc.b), (975, 896)], head="aO", dash="6 4")

    # =========================================================================
    # SISI KANAN: MOBILE FLUTTER CLEAN ARCHITECTURE (x: 1205 .. 2325)
    # =========================================================================
    uml_package(c, 1205, 82, 1120, 330, "Mobile::Presentation (Pages & Cubit State Management)", fill="#F7FAFD", tab_fill="#E1ECFA")
    uml_package(c, 1205, 432, 1120, 560, "Mobile::Domain (UseCases & Contracts «interface»)", fill="#FAFDFB", tab_fill="#E3F3E7")
    uml_package(c, 1205, 1012, 1120, 651, "Mobile::Data & Core (RepositoryImpl, TFLite On-Device & GPS)", fill="#FDFBF7", tab_fill="#FDEBD3")

    # Presentation Cubits
    cls_cap_cubit = uml_class(c, 1475, 138, "AttendanceCaptureCubit", [
        "- acquireLocation: AcquireAttendanceLocationUseCase",
        "- startLiveness: StartLivenessChallengeUseCase",
        "- submitAttendance: SubmitAttendanceUseCase",
        "- detectorService: DetectorService",
        "- embeddingService: EmbeddingService",
    ], [
        "+ initializeCapture(): Future<void>",
        "+ onFrameCaptured(bytes: Uint8List): Future<void>",
        "+ submitCheckInOrOut(isCheckIn: bool): Future<void>",
    ], w=420, hdr_fill="#E1ECFA")

    cls_enr_cubit = uml_class(c, 2035, 148, "FaceEnrollmentCubit", [
        "- getStatus: GetFaceEnrollmentStatusUseCase",
        "- extractSample: ExtractFaceSampleUseCase",
        "- submitEnroll: SubmitFaceEnrollmentUseCase",
    ], [
        "+ loadStatus(): Future<void>",
        "+ captureSample(bytes: Uint8List): Future<void>",
        "+ submitSamples(replace: bool): Future<void>",
    ], w=395, hdr_fill="#E1ECFA")

    # Domain UseCases
    cls_sub_uc = uml_class(c, 1435, 482, "SubmitAttendanceUseCase", [
        "- repository: AttendanceActionRepository",
    ], [
        "+ call(params: AttendanceParams): Future<Result>",
    ], w=355, hdr_fill="#E3F3E7")

    cls_enr_uc = uml_class(c, 2035, 482, "SubmitFaceEnrollmentUseCase", [
        "- repository: FaceEnrollmentRepository",
    ], [
        "+ call(embeddings: List, photo: File): Future<void>",
    ], w=375, hdr_fill="#E3F3E7")

    # Domain Interfaces («interface»)
    ifc_att_repo = uml_class(c, 1390, 675, "AttendanceActionRepository", [], [
        "+ submitAttendance(isCheckIn: bool, lat: double,",
        "    lng: double, emb: List<double>, photo): Future",
    ], stereo="interface", w=340, hdr_fill="#FFF6DC")

    ifc_face_repo = uml_class(c, 2065, 675, "FaceEnrollmentRepository", [], [
        "+ getFaceStatus(): Future<FaceEnrollmentStatus>",
        "+ enrollFace(embeddings: List, photo): Future<void>",
    ], stereo="interface", w=350, hdr_fill="#FFF6DC")

    ifc_det = uml_class(c, 1585, 835, "DetectorService", [
        "+ threshold: double = 0.52",
    ], [
        "+ initialize(): Future<void>",
        "+ detect(rawImage: Image): Future<FaceDetectionBox>",
    ], stereo="interface", w=330, hdr_fill="#FFF6DC")

    ifc_emb = uml_class(c, 1965, 835, "EmbeddingService", [], [
        "+ initialize(): Future<void>",
        "+ extractEmbedding(img: Image): Future<List<double>>",
    ], stereo="interface", w=345, hdr_fill="#FFF6DC")

    # Data & Core Implementations
    cls_att_impl = uml_class(c, 1385, 1068, "AttendanceRepositoryImpl", [
        "- remoteDataSource: AttendanceRemoteDataSource",
    ], [
        "+ submitAttendance(...): Future<SubmissionResult>",
    ], w=345, hdr_fill="#FEF3E2")

    cls_face_impl = uml_class(c, 2115, 1068, "FaceEnrollmentRepositoryImpl", [
        "- remoteDataSource: FaceEnrollmentRemoteDataSource",
    ], [
        "+ getFaceStatus(): Future<FaceEnrollmentStatus>",
        "+ enrollFace(embeddings: List, photo): Future<void>",
    ], w=355, hdr_fill="#FEF3E2")

    cls_det_impl = uml_class(c, 1575, 1265, "TfliteDetectorService", [
        "- interpreter: Interpreter (detector.tflite)",
        "- preprocess: PreprocessService",
    ], [
        "+ preprocessForDetector(img: Image): Float32List",
        "+ detect(rawImage: Image): Future<FaceDetectionBox>",
    ], w=345, hdr_fill="#EAF6EE")

    cls_emb_impl = uml_class(c, 1975, 1265, "TfliteEmbeddingService", [
        "- interpreter: Interpreter (siakar_embedding.tflite)",
        "- preprocess: PreprocessService",
    ], [
        "+ extractEmbedding(img: Image): Future<List<double>>",
        "+ runOnPreprocessedTensor(nhwc: Float32List): Future",
    ], w=360, hdr_fill="#EAF6EE")

    cls_prep = uml_class(c, 1775, 1485, "PreprocessService", [
        "+ ovalRxRatio: double",
        "+ ovalRyRatio: double",
    ], [
        "+ cropOvalFloor(img: Image): Image",
        "+ resizeBilinearHalfPixel(img: Image, size: int): Float32List",
        "+ preprocessToFloat32NHWC(img: Image): Float32List",
    ], w=385, hdr_fill="#EFE8F8")

    cls_api = uml_class(c, 1360, 1485, "ApiClient", [
        "- dio: Dio",
        "- secureStorage: FlutterSecureStorage",
    ], [
        "+ postMultipart(path: String, data: FormData): Future",
        "- attachAuthAndDeviceHeaders(): Future<void>",
    ], w=335, hdr_fill="#FEF3E2")

    cls_liv = uml_class(c, 2155, 1485, "LivenessService", [
        "- minCenterDelta: double",
    ], [
        "+ startChallenge(): LivenessChallenge",
        "+ verify(boxes: List<FaceDetectionBox>): bool",
    ], w=305, hdr_fill="#EAF6EE")

    # Mobile Dependencies (Cubit ..> UseCase, UseCase ..> Interface)
    c.arrow([(1435, cls_cap_cubit.b), cls_sub_uc.top()], head="aO", dash="6 4")
    c.arrow([cls_enr_cubit.bot(), cls_enr_uc.top()], head="aO", dash="6 4")
    c.arrow([(1410, cls_sub_uc.b), (1410, ifc_att_repo.t)], head="aO", dash="6 4")
    c.arrow([(2050, cls_enr_uc.b), (2050, ifc_face_repo.t)], head="aO", dash="6 4")

    # Mobile Realizations (Impl ..|> «interface», panah putus-putus segitiga kosong aT!)
    c.arrow([(1385, cls_att_impl.t), (1385, ifc_att_repo.b)], head="aT", dash="7 4")
    c.arrow([(2210, cls_face_impl.t), (2210, ifc_face_repo.b)], head="aT", dash="7 4")
    c.arrow([(1575, cls_det_impl.t), (1575, ifc_det.b)], head="aT", dash="7 4")
    c.arrow([(1905, cls_emb_impl.t), (1905, ifc_emb.b)], head="aT", dash="7 4")

    # Core ML & API Dependencies (jalur ortogonal bebas tabrakan kotak)
    c.arrow([cls_det_impl.bot(55), (1630, 1445), cls_prep.top(-70)], head="aO", dash="6 4")
    c.arrow([cls_emb_impl.bot(-55), (1920, 1445), cls_prep.top(70)], head="aO", dash="6 4")
    c.arrow([(1245, cls_att_impl.b), (1245, cls_api.t)], head="aO", dash="6 4")
    c.arrow([(1650, cls_cap_cubit.b), (1650, ifc_det.t)], head="aO", dash="6 4")
    c.arrow([(2235, cls_face_impl.b), (2235, cls_liv.t)], head="aO", dash="6 4")

    # Garis jembatan lintas subsistem (ApiClient ..> Backend Controllers via HTTPS REST JSON)
    c.arrow([cls_api.left(), (1180, cls_api.cy), (1180, 320), cls_appr_ctrl.right(30)], head="aO", dash="8 4", stroke="#1F6B33")
    c.label(1180, 900, "HTTPS\nREST\nJSON", size=11.5, fill="#1F6B33")

    # =========================================================================
    # LEGENDA SIMBOL UML CLASS DIAGRAM DI BAGIAN BAWAH
    # =========================================================================
    ly = 1732
    c.rect(35, ly - 44, W - 70, 88, fill="#F8FAF8", stroke="#CFDDD2", sw=1.4, rx=8)
    c.text(60, ly - 16, "Legenda Notasi UML Class Diagram:", size=12.5, bold=True)

    # Baris 1 legenda: Visibilitas & garis
    c.text(330, ly - 16, "Visibilitas:  + public   ·   - private   ·   # protected", size=12, fill=INK)

    c.arrow([(720, ly - 20), (790, ly - 20)], head="aT")
    c.text(802, ly - 16, "Generalization (Inheritance)", size=12)

    c.arrow([(1040, ly - 20), (1110, ly - 20)], head="aT", dash="7 4")
    c.text(1122, ly - 16, "Realization (Implements «interface»)", size=12)

    c.arrow([(1415, ly - 20), (1485, ly - 20)], head="aO", dash="6 4")
    c.text(1497, ly - 16, "Dependency (Uses)", size=12)

    c.line(1675, ly - 20, 1745, ly - 20, sw=1.6)
    c.text(1757, ly - 16, "Association (+ Multiplicity 1, 0..1, 0..*)", size=12)

    # Baris 2 legenda: Composition, Aggregation, Package, Self-Association
    c.arrow([(330, ly + 22), (405, ly + 22)], head=None, tail="aDf")
    c.text(417, ly + 26, "Composition (siklus hidup terikat / cascadeOnDelete)", size=12)

    c.arrow([(805, ly + 22), (880, ly + 22)], head=None, tail="aDo")
    c.text(892, ly + 26, "Aggregation (pengelompokan longgar / nullOnDelete)", size=12)

    c.rect(1285, ly + 10, 44, 22, fill="#FAFDFB", stroke="#7A8F80", sw=1.4)
    c.rect(1285, ly + 3, 24, 8, fill="#E3F3E7", stroke="#7A8F80", sw=1.2)
    c.text(1340, ly + 26, "Package (modul arsitektur)", size=12)

    c.text(1560, ly + 26, "Self-Association: Karyawan.id_atasan (0..1 atasan membawahi 0..* bawahan)", size=12, fill=GREY)

    c.save(out)
    return c
