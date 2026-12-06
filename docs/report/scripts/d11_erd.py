"""11 - Entity Relationship Diagram (ERD) lengkap 12 tabel basis data SIAKAR."""
from svglib import Canvas, Shape, tw, INK, GREEN, GREY, LINE


def entity_table(c, cx, top_y, name, cols, w=340, hdr_fill="#1E1E49"):
    """Gambar tabel entitas ERD dengan atribut bertanda PK (garis bawah), FK, UQ, dan tipe data."""
    hdr_h = 34
    row_h = 22
    h = hdr_h + len(cols) * row_h + 10
    x0 = cx - w / 2
    c.rect(x0, top_y, w, h, fill="#FFFFFF", stroke=LINE, sw=1.8, rx=4)
    c.rect(x0, top_y, w, hdr_h, fill=hdr_fill, stroke=LINE, sw=1.8, rx=4)
    c.rect(x0, top_y + hdr_h - 6, w, 6, fill=hdr_fill, stroke="none", sw=0)
    c.line(x0, top_y + hdr_h, x0 + w, top_y + hdr_h, stroke=LINE, sw=1.6)
    c.text(cx, top_y + 23, name, size=14, bold=True, anchor="middle", fill="#ffffff")

    # garis pemisah kolom badge PK/FK
    c.line(x0 + 52, top_y + hdr_h, x0 + 52, top_y + h, stroke="#DCE4DE", sw=1.1)

    for idx, (tag, col_name, col_type) in enumerate(cols):
        ry = top_y + hdr_h + 4 + idx * row_h
        if idx % 2 == 1:
            c.rect(x0 + 1, ry - 2, w - 2, row_h, fill="#F8FBF9", stroke="none", sw=0)
        c.line(x0 + 52, ry - 2, x0 + 52, ry - 2 + row_h, stroke="#DCE4DE", sw=1.1)

        if tag:
            tag_col = "#9A5B00" if "PK" in tag else ("#1F4E8C" if "FK" in tag else "#1F6B33")
            c.text(x0 + 26, ry + 13, tag, size=10.5, bold=True, anchor="middle", fill=tag_col)

        is_pk = "PK" in tag
        c.text(x0 + 60, ry + 13, col_name, size=12, bold=is_pk, underline=is_pk, fill=INK)
        c.text(x0 + w - 10, ry + 13, col_type, size=11, anchor="end", fill=GREY)

    return Shape(cx, top_y + h / 2, w, h)


def rel_diamond(c, cx, cy, label, w=116, h=48, fill="#FFF6DC"):
    c.poly([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)], fill=fill, stroke=LINE, sw=1.6)
    c.mtext(cx, cy, label, size=11.5, bold=True, fill="#7A4900")
    return Shape(cx, cy, w, h)


def crow_end(c, x, y, direction, many=False, optional=False):
    """Gambar penanda Crow's Foot + garis tegak lurus di ujung entitas.
    direction = arah DARI entitas keluar menuju garis ('right','left','up','down')."""
    dx, dy = {"right": (1, 0), "left": (-1, 0), "down": (0, 1), "up": (0, -1)}[direction]
    px, py = -dy, dx
    # Garis / kaki di dekat entitas
    if many:
        # Crow's foot (3 cabang dari titik 14px ke tepi entitas)
        bx, by = x + dx * 14, y + dy * 14
        c.line(bx, by, x + px * 7, y + py * 7, sw=1.6)
        c.line(bx, by, x - px * 7, y - py * 7, sw=1.6)
        c.line(bx, by, x, y, sw=1.6)
    else:
        # Satu garis tegak lurus (one) di jarak 9px
        tx, ty = x + dx * 9, y + dy * 9
        c.line(tx - px * 7, ty - py * 7, tx + px * 7, ty + py * 7, sw=1.7)

    # Indikator wajib (|) vs opsional (o) di jarak 20px
    ox, oy = x + dx * 21, y + dy * 21
    if optional:
        c.ellipse(ox, oy, 4.8, 4.8, fill="#ffffff", stroke=LINE, sw=1.5)
    else:
        c.line(ox - px * 6.5, oy - py * 6.5, ox + px * 6.5, oy + py * 6.5, sw=1.6)


def card_badge(c, x, y, txt):
    c.label(x, y, txt, size=11.5, fill="#1E1E49", pad=2, bg="#EEF5F0")


def build(out):
    W, H = 2240, 1700
    c = Canvas(W, H, "Entity Relationship Diagram (ERD) — 12 Tabel Basis Data SIAKAR")
    c.text(W / 2, 58, "Notasi Standar ERD: Entitas, Atribut (PK bergaris bawah, FK, UQ), Belah Ketupat Relasi, serta Kardinalitas Crow's Foot (1:1 & 1:N)",
           size=13.5, anchor="middle", fill=GREY)

    # =========================================================================
    # BARIS 1 (ATAS): departemen, jabatan, pengguna, personal_access_tokens
    # =========================================================================
    e_dept = entity_table(c, 220, 105, "departemen", [
        ("PK", "id_departemen", "BIGINT"),
        ("", "nama_departemen", "VARCHAR(100)"),
    ], w=320, hdr_fill="#1F6B33")

    e_jab = entity_table(c, 690, 105, "jabatan", [
        ("PK", "id_jabatan", "BIGINT"),
        ("", "nama_jabatan", "VARCHAR(100)"),
    ], w=320, hdr_fill="#1F6B33")

    e_user = entity_table(c, 1340, 105, "pengguna", [
        ("PK", "id_pengguna", "BIGINT"),
        ("FK", "id_karyawan", "BIGINT NULL"),
        ("UQ", "username", "VARCHAR(100)"),
        ("", "password_hash", "VARCHAR(255)"),
        ("", "role", "ENUM(3)"),
        ("", "device_id", "VARCHAR(255)"),
        ("", "last_login", "DATETIME"),
    ], w=350, hdr_fill="#1E1E49")

    e_pat = entity_table(c, 1980, 105, "personal_access_tokens", [
        ("PK", "id", "BIGINT"),
        ("FK", "tokenable_type", "VARCHAR(255)"),
        ("FK", "tokenable_id", "BIGINT"),
        ("", "name", "TEXT"),
        ("UQ", "token", "VARCHAR(64)"),
        ("", "abilities", "TEXT NULL"),
        ("", "last_used_at", "TIMESTAMP"),
        ("", "expires_at", "TIMESTAMP"),
        ("", "created_at / updated_at", "TIMESTAMP"),
    ], w=370, hdr_fill="#4A4E69")

    # =========================================================================
    # BARIS 2 (TENGAH): data_wajah, karyawan (pusat), jadwal_karyawan, shift
    # =========================================================================
    e_face = entity_table(c, 220, 565, "data_wajah", [
        ("PK", "id_wajah", "BIGINT"),
        ("FK", "id_karyawan", "BIGINT"),
        ("", "embedding (Crypt)", "LONGTEXT"),
        ("", "foto_referensi", "VARCHAR(255)"),
        ("", "tanggal_daftar", "DATETIME"),
        ("", "aktif", "BOOLEAN"),
    ], w=330, hdr_fill="#1E1E49")

    e_kar = entity_table(c, 770, 485, "karyawan", [
        ("PK", "id_karyawan", "BIGINT"),
        ("UQ", "nik", "VARCHAR(50)"),
        ("", "nama", "VARCHAR(150)"),
        ("", "jenis_kelamin", "ENUM('L','P')"),
        ("", "tanggal_lahir", "DATE"),
        ("", "email", "VARCHAR(150)"),
        ("", "no_hp", "VARCHAR(30)"),
        ("", "alamat", "TEXT NULL"),
        ("", "tanggal_masuk", "DATE"),
        ("FK", "id_departemen", "BIGINT NULL"),
        ("FK", "id_jabatan", "BIGINT NULL"),
        ("FK", "id_atasan", "BIGINT NULL"),
        ("", "status_aktif", "BOOLEAN"),
    ], w=360, hdr_fill="#1E1E49")

    e_jadwal = entity_table(c, 1390, 565, "jadwal_karyawan", [
        ("PK", "id_jadwal", "BIGINT"),
        ("FK,UQ", "id_karyawan", "BIGINT"),
        ("FK", "id_shift", "BIGINT"),
        ("UQ", "tanggal", "DATE"),
    ], w=340, hdr_fill="#1F6B33")

    e_shift = entity_table(c, 1980, 555, "shift", [
        ("PK", "id_shift", "BIGINT"),
        ("", "nama_shift", "VARCHAR(100)"),
        ("", "jam_masuk", "TIME"),
        ("", "jam_pulang", "TIME"),
        ("", "toleransi_menit", "INT"),
    ], w=340, hdr_fill="#1F6B33")

    # =========================================================================
    # BARIS 3 (BAWAH): pengajuan_izin, absensi, lokasi_kantor, hari_libur
    # =========================================================================
    e_izin = entity_table(c, 340, 1140, "pengajuan_izin", [
        ("PK", "id_izin", "BIGINT"),
        ("FK", "id_karyawan", "BIGINT"),
        ("FK", "id_penyetuju", "BIGINT NULL"),
        ("", "jenis", "ENUM(3)"),
        ("", "tanggal_mulai", "DATE"),
        ("", "tanggal_selesai", "DATE"),
        ("", "alasan", "TEXT"),
        ("", "lampiran", "VARCHAR(255)"),
        ("", "status", "ENUM(3)"),
        ("", "tanggal_pengajuan", "DATETIME"),
    ], w=355, hdr_fill="#1E1E49")

    e_abs = entity_table(c, 1210, 1060, "absensi", [
        ("PK", "id_absensi", "BIGINT"),
        ("FK,UQ", "id_karyawan", "BIGINT"),
        ("FK", "id_shift", "BIGINT NULL"),
        ("FK", "id_lokasi", "BIGINT NULL"),
        ("UQ", "tanggal", "DATE"),
        ("", "jam_masuk / jam_pulang", "TIME NULL"),
        ("", "lat_masuk / long_masuk", "DECIMAL"),
        ("", "lat_pulang / long_pulang", "DECIMAL"),
        ("", "foto_masuk / foto_pulang", "VARCHAR(255)"),
        ("", "skor_wajah", "DECIMAL(5,4)"),
        ("", "status", "ENUM(6)"),
        ("", "keterangan", "TEXT NULL"),
    ], w=375, hdr_fill="#1E1E49")

    e_lok = entity_table(c, 1960, 965, "lokasi_kantor", [
        ("PK", "id_lokasi", "BIGINT"),
        ("", "nama_lokasi", "VARCHAR(150)"),
        ("", "latitude", "DECIMAL(10,8)"),
        ("", "longitude", "DECIMAL(11,8)"),
        ("", "radius_meter", "INT"),
    ], w=345, hdr_fill="#1F6B33")

    e_libur = entity_table(c, 1960, 1235, "hari_libur", [
        ("PK", "id_libur", "BIGINT"),
        ("UQ", "tanggal", "DATE"),
        ("", "keterangan", "VARCHAR(255)"),
    ], w=345, hdr_fill="#1F6B33")
    c.text(1960, e_libur.b + 20, "* Referensi kalender kerja (dicek via tanggal oleh server)", size=11.5, italic=True, anchor="middle", fill=GREY)

    # =========================================================================
    # GARIS RELASI + BELAH KETUPAT + CROW'S FOOT & KARDINALITAS
    # =========================================================================
    # 1. departemen (0..1) --- menaungi --- (0..N) karyawan
    r_dept = rel_diamond(c, 455, 345, "menaungi", w=116, h=46)
    c.poly([(e_dept.cx, e_dept.b), (e_dept.cx, 345), (r_dept.l, 345)], close=False)
    c.poly([(r_dept.r, 345), (650, 345), (650, e_kar.t)], close=False)
    crow_end(c, e_dept.cx, e_dept.b, "down", many=False, optional=True)
    crow_end(c, 650, e_kar.t, "up", many=True, optional=True)
    card_badge(c, e_dept.cx + 26, e_dept.b + 26, "1")
    card_badge(c, 650 - 24, e_kar.t - 26, "N")

    # 2. jabatan (0..1) --- dijabat --- (0..N) karyawan
    r_jab = rel_diamond(c, 740, 345, "dijabat", w=110, h=46)
    c.poly([(e_jab.cx, e_jab.b), (e_jab.cx, 280), (740, 280), (740, r_jab.t)], close=False)
    c.line(740, r_jab.b, 740, e_kar.t)
    crow_end(c, e_jab.cx, e_jab.b, "down", many=False, optional=True)
    crow_end(c, 740, e_kar.t, "up", many=True, optional=True)
    card_badge(c, e_jab.cx + 24, e_jab.b + 24, "1")
    card_badge(c, 740 + 24, e_kar.t - 26, "N")

    # 3. karyawan (0..1) --- memiliki akun --- (0..1) pengguna (1:1)
    r_akun = rel_diamond(c, 1040, 205, "memiliki\nakun", w=122, h=52)
    c.poly([(860, e_kar.t), (860, 205), (r_akun.l, 205)], close=False)
    c.line(r_akun.r, 205, e_user.l, 205)
    crow_end(c, 860, e_kar.t, "up", many=False, optional=True)
    crow_end(c, e_user.l, 205, "left", many=False, optional=True)
    card_badge(c, 860 + 24, e_kar.t - 26, "1")
    card_badge(c, e_user.l - 34, 205 - 18, "1")

    # 4. pengguna (1) --- menerbitkan --- (0..N) personal_access_tokens
    r_pat = rel_diamond(c, 1655, 205, "menerbitkan", w=128, h=48)
    c.line(e_user.r, 205, r_pat.l, 205)
    c.line(r_pat.r, 205, e_pat.l, 205)
    crow_end(c, e_user.r, 205, "right", many=False, optional=False)
    crow_end(c, e_pat.l, 205, "left", many=True, optional=True)
    card_badge(c, e_user.r + 32, 205 - 18, "1")
    card_badge(c, e_pat.l - 32, 205 - 18, "N")

    # 5. karyawan (1) --- mendaftarkan --- (0..N) data_wajah
    r_face = rel_diamond(c, 485, 655, "mendaftarkan", w=134, h=48)
    c.line(e_face.r, 655, r_face.l, 655)
    c.line(r_face.r, 655, e_kar.l, 655)
    crow_end(c, e_kar.l, 655, "left", many=False, optional=False)
    crow_end(c, e_face.r, 655, "right", many=True, optional=True)
    card_badge(c, e_kar.l - 32, 655 - 18, "1")
    card_badge(c, e_face.r + 32, 655 - 18, "N")

    # 6. Self-Relationship: karyawan (0..1 atasan) --- membawahi --- (0..N bawahan)
    r_self = rel_diamond(c, 1055, 445, "membawahi\n(id_atasan)", w=134, h=54)
    c.poly([(920, e_kar.t), (920, 445), (r_self.l, 445)], close=False)
    c.poly([(r_self.cx, r_self.b), (r_self.cx, 540), (e_kar.r, 540)], close=False)
    crow_end(c, 920, e_kar.t, "up", many=False, optional=True)
    crow_end(c, e_kar.r, 540, "right", many=True, optional=True)
    card_badge(c, 920 + 48, e_kar.t - 22, "1 (atasan)")
    card_badge(c, e_kar.r + 54, 540 - 18, "N (bawahan)")

    # 7. karyawan (1) --- dijadwalkan --- (0..N) jadwal_karyawan
    r_jad = rel_diamond(c, 1085, 645, "dijadwalkan", w=128, h=48)
    c.line(e_kar.r, 645, r_jad.l, 645)
    c.line(r_jad.r, 645, e_jadwal.l, 645)
    crow_end(c, e_kar.r, 645, "right", many=False, optional=False)
    crow_end(c, e_jadwal.l, 645, "left", many=True, optional=True)
    card_badge(c, e_kar.r + 32, 645 - 18, "1")
    card_badge(c, e_jadwal.l - 32, 645 - 18, "N")

    # 8. shift (1) --- berlaku pada --- (0..N) jadwal_karyawan
    r_sh_jad = rel_diamond(c, 1685, 645, "berlaku pada", w=130, h=48)
    c.line(e_jadwal.r, 645, r_sh_jad.l, 645)
    c.line(r_sh_jad.r, 645, e_shift.l, 645)
    crow_end(c, e_shift.l, 645, "left", many=False, optional=False)
    crow_end(c, e_jadwal.r, 645, "right", many=True, optional=True)
    card_badge(c, e_shift.l - 32, 645 - 18, "1")
    card_badge(c, e_jadwal.r + 32, 645 - 18, "N")

    # 9a. karyawan (1) --- mengajukan --- (0..N) pengajuan_izin (id_karyawan)
    r_ajuk = rel_diamond(c, 555, 965, "mengajukan\n(id_karyawan)", w=142, h=54)
    c.poly([(650, e_kar.b), (650, 965), (r_ajuk.r, 965)], close=False)
    c.poly([(r_ajuk.l, 965), (275, 965), (275, e_izin.t)], close=False)
    crow_end(c, 650, e_kar.b, "down", many=False, optional=False)
    crow_end(c, 275, e_izin.t, "up", many=True, optional=True)
    card_badge(c, 650 - 24, e_kar.b + 26, "1")
    card_badge(c, 275 - 24, e_izin.t - 26, "N")

    # 9b. karyawan (0..1) --- menyetujui --- (0..N) pengajuan_izin (id_penyetuju)
    r_appr = rel_diamond(c, 610, 1065, "menyetujui\n(id_penyetuju)", w=144, h=54)
    c.poly([(735, e_kar.b), (735, 1065), (r_appr.r, 1065)], close=False)
    c.poly([(r_appr.l, 1065), (435, 1065), (435, e_izin.t)], close=False)
    crow_end(c, 735, e_kar.b, "down", many=False, optional=True)
    crow_end(c, 435, e_izin.t, "up", many=True, optional=True)
    card_badge(c, 735 + 24, e_kar.b + 26, "1")
    card_badge(c, 435 + 24, e_izin.t - 26, "N")

    # 10. karyawan (1) --- mencatat --- (0..N) absensi
    r_abs = rel_diamond(c, 885, 965, "mencatat", w=120, h=48)
    c.poly([(835, e_kar.b), (835, 965), (r_abs.l, 965)], close=False)
    c.poly([(r_abs.r, 965), (1120, 965), (1120, e_abs.t)], close=False)
    crow_end(c, 835, e_kar.b, "down", many=False, optional=False)
    crow_end(c, 1120, e_abs.t, "up", many=True, optional=True)
    card_badge(c, 835 + 24, e_kar.b + 26, "1")
    card_badge(c, 1120 - 24, e_abs.t - 26, "N")

    # 11. shift (0..1) --- mengacu shift --- (0..N) absensi
    r_sh_abs = rel_diamond(c, 1595, 865, "mengacu\nshift", w=124, h=52)
    c.poly([(1910, e_shift.b), (1910, 865), (r_sh_abs.r, 865)], close=False)
    c.poly([(r_sh_abs.l, 865), (1310, 865), (1310, e_abs.t)], close=False)
    crow_end(c, 1910, e_shift.b, "down", many=False, optional=True)
    crow_end(c, 1310, e_abs.t, "up", many=True, optional=True)
    card_badge(c, 1910 - 26, e_shift.b + 26, "1")
    card_badge(c, 1310 + 26, e_abs.t - 26, "N")

    # 12. lokasi_kantor (0..1) --- berlokasi di --- (0..N) absensi
    r_lok = rel_diamond(c, 1605, 1110, "berlokasi di", w=128, h=48)
    c.line(e_abs.r, 1110, r_lok.l, 1110)
    c.line(r_lok.r, 1110, e_lok.l, 1110)
    crow_end(c, e_lok.l, 1110, "left", many=False, optional=True)
    crow_end(c, e_abs.r, 1110, "right", many=True, optional=True)
    card_badge(c, e_lok.l - 32, 1110 - 18, "1")
    card_badge(c, e_abs.r + 32, 1110 - 18, "N")

    # =========================================================================
    # LEGENDA SIMBOL ERD DI BAGIAN BAWAH
    # =========================================================================
    ly = 1585
    c.rect(60, ly - 48, W - 120, 96, fill="#F8FAF8", stroke="#CFDDD2", sw=1.4, rx=8)
    c.text(90, ly - 18, "Legenda Simbol ERD:", size=13, bold=True)

    # Entitas
    c.rect(255, ly - 34, 92, 26, fill="#1E1E49", stroke=LINE, sw=1.4, rx=3)
    c.text(301, ly - 17, "entitas", size=11.5, bold=True, anchor="middle", fill="#fff")
    c.text(360, ly - 17, "Entitas (Tabel Basis Data)", size=12)

    # Relasi Diamond
    rel_diamond(c, 615, ly - 21, "relasi", w=84, h=32)
    c.text(672, ly - 17, "Relasi Antar-Entitas", size=12)

    # PK / FK / UQ
    c.text(850, ly - 17, "PK", size=11.5, bold=True, fill="#9A5B00")
    c.text(876, ly - 17, "id_kolom", size=12, bold=True, underline=True)
    c.text(948, ly - 17, "= Primary Key ·", size=12, fill=GREY)
    c.text(1055, ly - 17, "FK", size=11.5, bold=True, fill="#1F4E8C")
    c.text(1080, ly - 17, "= Foreign Key ·", size=12, fill=GREY)
    c.text(1185, ly - 17, "UQ", size=11.5, bold=True, fill="#1F6B33")
    c.text(1214, ly - 17, "= Unique Constraint", size=12, fill=GREY)

    # Crow's Foot baris kedua legenda
    c.line(255, ly + 22, 315, ly + 22, sw=1.6)
    crow_end(c, 255, ly + 22, "right", many=False, optional=False)
    c.text(330, ly + 26, "Tepat Satu (1, wajib)", size=12)

    c.line(515, ly + 22, 575, ly + 22, sw=1.6)
    crow_end(c, 515, ly + 22, "right", many=False, optional=True)
    c.text(590, ly + 26, "Nol atau Satu (0..1, opsional)", size=12)

    c.line(835, ly + 22, 895, ly + 22, sw=1.6)
    crow_end(c, 835, ly + 22, "right", many=True, optional=True)
    c.text(910, ly + 26, "Nol atau Banyak (0..N / Crow's Foot)", size=12)

    c.text(1215, ly + 26, "Komposit Unik: uk_jadwal_karyawan_tanggal (id_karyawan, tanggal) & uk_absensi_karyawan_tanggal (id_karyawan, tanggal)", size=12, fill=GREY)

    c.save(out)
    return c
