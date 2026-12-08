"""Skrip utama pembangkit Laporan Akhir MPPL SIAKAR (.docx) + otomasi Word COM + verifikasi akhir.

Cara menjalankan:
    python docs/report/scripts/build_report.py
"""
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from docx.oxml.ns import qn  # noqa: E402
from docx_engine import AcademicReportBuilder  # noqa: E402
from sec_front_and_bab1_2 import build_front_matter, build_bab_1, build_bab_2  # noqa: E402
from sec_bab3_4 import build_bab_3, build_bab_4  # noqa: E402
from sec_bab5_6_end import (  # noqa: E402
    build_bab_5,
    build_bab_6,
    build_bibliography_and_appendices,
)

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DIAG_DIR = os.path.join(ROOT, "docs", "report", "diagrams")
ML_REPORTS_DIR = os.path.join(ROOT, "ml", "reports")
OUT_DOCX = os.path.join(ROOT, "docs", "report", "Laporan_Akhir_MPPL_SIAKAR.docx")


def update_fields_via_word_com(docx_path: str) -> bool:
    """Buka berkas .docx secara tersembunyi melalui Windows Word COM untuk mengisi nomor halaman aktual
    pada seluruh field PAGEREF, PAGE, SEQ, dan TablesOfContents tanpa perlu menekan F9 manual."""
    abs_path = os.path.abspath(docx_path)
    word = None
    doc = None
    try:
        import win32com.client  # type: ignore

        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0  # wdAlertsNone
        doc = word.Documents.Open(
            abs_path,
            ConfirmConversions=False,
            ReadOnly=False,
            AddToRecentFiles=False,
            Visible=False,
        )

        # Hitung ulang tata letak halaman penuh terlebih dahulu
        doc.Repaginate()

        # Perbarui nomor halaman pada seluruh TablesOfContents & TablesOfFigures
        for toc in doc.TablesOfContents:
            try:
                toc.UpdatePageNumbers()
            except Exception:
                pass

        for tof in doc.TablesOfFigures:
            try:
                tof.UpdatePageNumbers()
            except Exception:
                pass

        # Perbarui seluruh field PAGEREF, SEQ, dan PAGE di setiap StoryRange
        # (lewati wdFieldTOC=13 agar format miring istilah asing & baris tunggal BAB tetap terjaga)
        def _update_non_toc_fields(fields_col):
            for fld in fields_col:
                if fld.Type != 13:  # 13 = wdFieldTOC
                    fld.Update()

        for story in doc.StoryRanges:
            _update_non_toc_fields(story.Fields)
            while story.NextStoryRange is not None:
                story = story.NextStoryRange
                _update_non_toc_fields(story.Fields)

        doc.Repaginate()
        _update_non_toc_fields(doc.Fields)
        doc.Save()
        print("Word COM Automation : BERHASIL (seluruh nomor halaman PAGEREF/TOC/Header/Footer diperbarui aktual)")
        return True
    except Exception as exc:
        print(f"Word COM Automation : DILEWATI / FALLBACK ({exc})")
        return False
    finally:
        if doc is not None:
            try:
                doc.Close(SaveChanges=False)
            except Exception:
                pass
        if word is not None:
            try:
                word.Quit()
            except Exception:
                pass


def _collect_non_code_text(paragraph) -> str:
    """Ambil gabungan teks run non-Consolas pada sebuah paragraf (agar path CLI `admin/*` tidak dianggap kebocoran markdown)."""
    chunks = []
    for r in paragraph._p.iter(qn("w:r")):
        rPr = r.find(qn("w:rPr"))
        is_consolas = False
        if rPr is not None:
            rf = rPr.find(qn("w:rFonts"))
            if rf is not None and rf.get(qn("w:ascii")) == "Consolas":
                is_consolas = True
        if is_consolas:
            continue
        for t in r.findall(qn("w:t")):
            if t.text:
                chunks.append(t.text)
    return "".join(chunks)


def verify_docx(docx_path: str, com_updated: bool = False):
    """Pemeriksaan otomatis kepatuhan spesifikasi akademik pada berkas .docx hasil generasi."""
    from docx import Document

    doc = Document(docx_path)
    print(f"=== VERIFIKASI OTOMATIS: {os.path.basename(docx_path)} ===")
    print(f"Ukuran berkas     : {os.path.getsize(docx_path) / (1024 * 1024):.2f} MB ({os.path.getsize(docx_path):,} bytes)")
    print(f"Jumlah section    : {len(doc.sections)}")

    # (a) Cek kertas A4, margin 3-3-4-3 cm, pgNumType & different_first_page_header_footer
    for idx, sec in enumerate(doc.sections, start=1):
        w_cm = round(sec.page_width.cm, 2)
        h_cm = round(sec.page_height.cm, 2)
        t_cm = round(sec.top_margin.cm, 2)
        r_cm = round(sec.right_margin.cm, 2)
        l_cm = round(sec.left_margin.cm, 2)
        b_cm = round(sec.bottom_margin.cm, 2)
        assert (w_cm, h_cm) == (21.0, 29.7), f"Section {idx} bukan A4: {(w_cm, h_cm)}"
        assert (t_cm, r_cm, l_cm, b_cm) == (3.0, 3.0, 4.0, 3.0), f"Margin Section {idx} salah: {(t_cm, r_cm, l_cm, b_cm)}"

        pg = sec._sectPr.find(qn("w:pgNumType"))
        # Dalam standar ECMA-376 OpenXML, w:fmt="decimal" adalah nilai bawaan kanonik saat Microsoft Word menyimpan dokumen
        raw_fmt = pg.get(qn("w:fmt")) if pg is not None else None
        fmt = raw_fmt or "decimal"
        start = pg.get(qn("w:start")) if pg is not None else None
        diff_fp = bool(sec.different_first_page_header_footer)
        print(f"  Section {idx:02d}      : A4 ({w_cm}x{h_cm} cm) | Margin T={t_cm} R={r_cm} L={l_cm} B={b_cm} cm | fmt={fmt} start={start} | diffFirstPage={diff_fp}")

        if idx == 1:
            assert fmt == "lowerRoman" and start == "1" and diff_fp is True
        elif idx == 2:
            assert fmt == "lowerRoman" and start is None and diff_fp is False
        elif idx == 3:
            assert fmt == "decimal" and start == "1" and diff_fp is True
        else:
            assert fmt == "decimal" and start is None and diff_fp is True

    # (b) Cek 0 karakter '*' atau '**' mentah pada seluruh paragraf dan seluruh sel tabel
    leaked_asterisks = []
    forbidden_phrases = [
        "Tekan Ctrl+A",
        "Ringkasan urutan tabel",
        "Ringkasan urutan gambar",
        "[Isi Kota]",
    ]
    found_forbidden = []

    all_paragraphs = list(doc.paragraphs)
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                all_paragraphs.extend(cell.paragraphs)

    for p in all_paragraphs:
        full_txt = p.text or ""
        non_code_txt = _collect_non_code_text(p)
        # Cek apakah ada '*' di luar keterangan catatan kaki "* Referensi..."
        stripped = non_code_txt.lstrip()
        check_txt = stripped[1:] if stripped.startswith("* ") else non_code_txt
        if "*" in check_txt:
            leaked_asterisks.append(non_code_txt[:120])
        for fp in forbidden_phrases:
            if fp in full_txt:
                found_forbidden.append((fp, full_txt[:100]))
        if full_txt.strip() == "Contents":
            found_forbidden.append(("Contents", full_txt))

    assert not leaked_asterisks, f"Ditemukan bintang markdown mentah bocor: {leaked_asterisks}"
    assert not found_forbidden, f"Ditemukan teks terlarang: {found_forbidden}"
    print("Cek karakter '*'  : LULUS (0 karakter '*' atau '**' bocor di seluruh paragraf & sel tabel)")

    # (c) Cek Styles Heading 1..4 (outlineLvl 0..3) & List Number + w:numPr
    for lvl_idx, sname in enumerate(["Heading 1", "Heading 2", "Heading 3", "Heading 4"]):
        assert sname in doc.styles, f"Style {sname} tidak ditemukan!"
        st = doc.styles[sname]
        ol = st.element.find(f".//{qn('w:outlineLvl')}")
        assert ol is not None and ol.get(qn("w:val")) == str(lvl_idx), f"outlineLvl {sname} tidak sesuai!"
    assert "List Number" in doc.styles, "Style List Number tidak ditemukan!"

    list_num_paras = [p for p in doc.paragraphs if p.style and p.style.name == "List Number"]
    assert len(list_num_paras) >= 24, f"Paragraf List Number kurang dari yang diharapkan: {len(list_num_paras)}"
    for lp in list_num_paras:
        assert lp._p.find(f".//{qn('w:numPr')}") is not None, "Paragraf List Number tidak memiliki w:numPr!"
    print(f"Styles & Numbering: LULUS (Heading 1..4 outlineLvl 0..3 aktif, {len(list_num_paras)} item List Number OpenXML)")

    # (d) Cek Hyperlink, Bookmark, dan Nomor Halaman Aktual pada Daftar Isi, Daftar Tabel, Daftar Gambar
    with zipfile.ZipFile(docx_path, "r") as zf:
        names = zf.namelist()
        media_files = sorted([n for n in names if n.startswith("word/media/")])
        settings_xml = zf.read("word/settings.xml").decode("utf-8")
        doc_xml = zf.read("word/document.xml").decode("utf-8")

    root = ET.fromstring(doc_xml)
    hyperlinks = root.findall(f".//{qn('w:hyperlink')}")
    bookmarks = {
        bm.get(qn("w:name"))
        for bm in root.findall(f".//{qn('w:bookmarkStart')}")
        if bm.get(qn("w:name"))
    }

    internal_links = [h for h in hyperlinks if h.get(qn("w:anchor"))]
    assert len(internal_links) >= 90, f"Jumlah hyperlink daftar terlalu sedikit: {len(internal_links)}"
    missing_targets = [
        h.get(qn("w:anchor"))
        for h in internal_links
        if h.get(qn("w:anchor")) not in bookmarks
    ]
    assert not missing_targets, f"Ada hyperlink yang bookmark targetnya tidak ditemukan: {missing_targets[:5]}"

    # Ekstrak contoh baris hasil render pada Daftar Isi, Daftar Tabel, dan Daftar Gambar
    sample_pages = []
    for hl in internal_links:
        anchor = hl.get(qn("w:anchor"), "")
        texts = [t.text for t in hl.findall(f".//{qn('w:t')}") if t.text]
        if texts:
            sample_pages.append((anchor, "".join(texts[:-1]).strip(), texts[-1].strip()))

    roman_seen = any(pg in ("ii", "iii", "iv", "v", "vi", "vii", "viii") for _, _, pg in sample_pages)
    high_arabic_seen = any(pg.isdigit() and int(pg) >= 10 for _, _, pg in sample_pages)
    assert roman_seen and high_arabic_seen, (
        f"Nomor halaman aktual belum terisi penuh (roman={roman_seen}, arabic>=10={high_arabic_seen}). Contoh: {sample_pages[:10]}"
    )

    if not com_updated:
        assert "updateFields" in settings_xml, "w:updateFields belum aktif!"
    else:
        # Pastikan Lembar Pengesahan tepat di halaman ii dan Bab I tepat di halaman 1
        page_by_label = {lbl: pg for _, lbl, pg in sample_pages}
        assert page_by_label.get("LEMBAR PENGESAHAN") == "ii", f"Lembar Pengesahan bukan di halaman ii: {page_by_label.get('LEMBAR PENGESAHAN')}"
        assert page_by_label.get("BAB I PENDAHULUAN") == "1", f"Bab I bukan di halaman 1: {page_by_label.get('BAB I PENDAHULUAN')}"
    assert len(media_files) == 15, f"Diharapkan 15 gambar PNG tertanam, ditemukan {len(media_files)}"

    print(f"Hyperlink & TOC   : LULUS ({len(internal_links)} hyperlink internal valid -> {len(bookmarks)} bookmark)")
    print("Contoh entri TOC  :")
    for _, lbl, pg in sample_pages[:5] + sample_pages[8:12] + sample_pages[-4:]:
        print(f"    {lbl[:62]:<62} ... {pg}")
    print(f"Gambar tertanam   : {len(media_files)} berkas PNG di word/media/")
    print("=== SELURUH PEMERIKSAAN OTOMATIS LULUS 100% ===")


def main():
    rb = AcademicReportBuilder()
    build_front_matter(rb)
    build_bab_1(rb)
    build_bab_2(rb)
    build_bab_3(rb, DIAG_DIR)
    build_bab_4(rb, DIAG_DIR)
    build_bab_5(rb, ML_REPORTS_DIR)
    build_bab_6(rb)
    build_bibliography_and_appendices(rb)

    # Bangun DAFTAR ISI, DAFTAR TABEL, dan DAFTAR GAMBAR lengkap dengan hyperlink & PAGEREF
    rb.finalize_all_indices()
    rb.save(OUT_DOCX)

    print(f"Berhasil membangun draf awal: {OUT_DOCX}")
    print(f"Total Heading TOC    : {len(rb.toc_entries)}")
    print(f"Total Tabel Bernomor : {rb.tbl_seq}")
    print(f"Total Gambar Bernomor: {rb.fig_seq}")

    # Jalankan Microsoft Word secara headless via COM untuk mengisi nomor halaman aktual
    com_ok = update_fields_via_word_com(OUT_DOCX)

    # Jalankan verifikasi struktural & konten akhir
    verify_docx(OUT_DOCX, com_updated=com_ok)


if __name__ == "__main__":
    main()
