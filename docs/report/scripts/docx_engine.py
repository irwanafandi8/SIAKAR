"""Mesin tata letak akademik Microsoft Word (.docx) untuk Laporan Akhir MPPL SIAKAR.

Menangani:
- Kertas A4 (21 x 29,7 cm) & margin Atas 3 cm, Kanan 3 cm, Kiri 4 cm, Bawah 3 cm.
- Built-in Styles eksplisit: Normal, Heading 1..Heading 4 (outlineLvl 0..3),
  List Number & List Bullet berbasis OpenXML w:numbering, Caption, serta TOC 1..4.
- Parser inline deterministik berbasis state-machine (**tebal**, *miring*, ***tebal-miring***,
  **tebal dengan *miring* bersarang**, dan `kode` Consolas) tanpa kebocoran karakter '*'.
- Bookmark internal unik (w:bookmarkStart / w:bookmarkEnd) pada setiap Heading 1..4,
  Caption Tabel (SEQ Tabel), dan Caption Gambar (SEQ Gambar).
- Pembangunan DAFTAR ISI (TOC \\o "1-4" \\h \\z \\u), DAFTAR TABEL (TOC \\h \\z \\c "Tabel"),
  dan DAFTAR GAMBAR (TOC \\h \\z \\c "Gambar") yang langsung terisi lengkap dengan
  w:hyperlink internal + tab leader titik-titik 14 cm + field PAGEREF.
"""
import os
from PIL import Image
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY_HEX = "1E1E49"
GREEN_HEX = "1F6B33"
MUTED_HEX = "5B5B7A"
BORDER_SUBTLE = "CBD5E1"
HEADER_FILL = "EEF3F8"
CODE_FILL = "F4F6F9"
PLACEHOLDER_FILL = "FAFBFD"

BLACK = RGBColor(0, 0, 0)
NAVY_RGB = RGBColor(0x1E, 0x1E, 0x49)
MUTED_RGB = RGBColor(0x4A, 0x55, 0x68)

# Lebar area cetak A4 dengan margin kiri 4 cm & kanan 3 cm = 14,0 cm = 7937 dxa (twips)
RIGHT_TAB_DXA = "7937"
HANGING_LIST_DXA = "482"  # ~0,85 cm


def set_east_asia_font(rPr, font_name="Times New Roman"):
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:cs"), font_name)
    rFonts.set(qn("w:eastAsia"), font_name)


def set_style_outline_lvl(style, level_int: int):
    pPr = style.element.get_or_add_pPr()
    ol = pPr.find(qn("w:outlineLvl"))
    if ol is None:
        ol = OxmlElement("w:outlineLvl")
        pPr.append(ol)
    ol.set(qn("w:val"), str(level_int))


def set_paragraph_right_dot_tab(p_or_style_el, pos_dxa=RIGHT_TAB_DXA):
    pPr = p_or_style_el.get_or_add_pPr()
    tabs = pPr.find(qn("w:tabs"))
    if tabs is None:
        tabs = OxmlElement("w:tabs")
        pPr.append(tabs)
    else:
        for child in list(tabs):
            tabs.remove(child)
    tab = OxmlElement("w:tab")
    tab.set(qn("w:val"), "right")
    tab.set(qn("w:leader"), "dot")
    tab.set(qn("w:pos"), str(pos_dxa))
    tabs.append(tab)


def configure_a4_margins(section):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(3.0)
    section.right_margin = Cm(3.0)
    section.left_margin = Cm(4.0)
    section.bottom_margin = Cm(3.0)
    section.header_distance = Cm(1.5)
    section.footer_distance = Cm(1.5)


def set_pg_num_type(section, fmt="decimal", start=None):
    sectPr = section._sectPr
    pgNumType = sectPr.find(qn("w:pgNumType"))
    if pgNumType is None:
        pgNumType = OxmlElement("w:pgNumType")
        sectPr.append(pgNumType)
    pgNumType.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNumType.set(qn("w:start"), str(start))
    elif qn("w:start") in pgNumType.attrib:
        del pgNumType.attrib[qn("w:start")]


def clear_container(container):
    for p in list(container.paragraphs):
        p_el = p._element
        p_el.getparent().remove(p_el)
    container.add_paragraph()


def unlink_all_headers_footers(section):
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    section.first_page_header.is_linked_to_previous = False
    section.first_page_footer.is_linked_to_previous = False
    clear_container(section.header)
    clear_container(section.footer)
    clear_container(section.first_page_header)
    clear_container(section.first_page_footer)


def make_run_element(text=None, size=12, bold=False, italic=False, color_hex="000000", font_name="Times New Roman"):
    """Bangun elemen <w:r> murni (dapat disisipkan ke <w:p> maupun <w:hyperlink>)."""
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    set_east_asia_font(rPr, font_name)
    if bold:
        rPr.append(OxmlElement("w:b"))
        rPr.append(OxmlElement("w:bCs"))
    if italic:
        rPr.append(OxmlElement("w:i"))
        rPr.append(OxmlElement("w:iCs"))
    if color_hex:
        col = OxmlElement("w:color")
        col.set(qn("w:val"), color_hex)
        rPr.append(col)
    half_pt = str(int(round(size * 2)))
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), half_pt)
    szCs = OxmlElement("w:szCs")
    szCs.set(qn("w:val"), half_pt)
    rPr.append(sz)
    rPr.append(szCs)
    r.append(rPr)

    if text is not None:
        lines = text.split("\n")
        for idx, ln in enumerate(lines):
            if idx > 0:
                r.append(OxmlElement("w:br"))
            if ln:
                t = OxmlElement("w:t")
                if ln.startswith(" ") or ln.endswith(" ") or "  " in ln:
                    t.set(qn("xml:space"), "preserve")
                t.text = ln
                r.append(t)
    return r


def append_complex_field(parent_el, instr_text, default_text="", size=11, bold=False, italic=False, font_name="Times New Roman", color_hex="000000"):
    """Tambahkan complex field (<w:fldChar begin> .. <w:instrText> .. <w:fldChar separate> .. <w:fldChar end>) ke parent_el (<w:p> atau <w:hyperlink>)."""
    r_begin = make_run_element(None, size=size, bold=bold, italic=italic, color_hex=color_hex, font_name=font_name)
    fb = OxmlElement("w:fldChar")
    fb.set(qn("w:fldCharType"), "begin")
    r_begin.append(fb)
    parent_el.append(r_begin)

    r_instr = make_run_element(None, size=size, bold=bold, italic=italic, color_hex=color_hex, font_name=font_name)
    ins = OxmlElement("w:instrText")
    ins.set(qn("xml:space"), "preserve")
    ins.text = f" {instr_text} "
    r_instr.append(ins)
    parent_el.append(r_instr)

    r_sep = make_run_element(None, size=size, bold=bold, italic=italic, color_hex=color_hex, font_name=font_name)
    fs = OxmlElement("w:fldChar")
    fs.set(qn("w:fldCharType"), "separate")
    r_sep.append(fs)
    parent_el.append(r_sep)

    if default_text:
        parent_el.append(make_run_element(default_text, size=size, bold=bold, italic=italic, color_hex=color_hex, font_name=font_name))

    r_end = make_run_element(None, size=size, bold=bold, italic=italic, color_hex=color_hex, font_name=font_name)
    fe = OxmlElement("w:fldChar")
    fe.set(qn("w:fldCharType"), "end")
    r_end.append(fe)
    parent_el.append(r_end)


def add_xml_field(paragraph, instr_text, default_text="", size=11, bold=False, italic=False, font_name="Times New Roman"):
    append_complex_field(paragraph._p, instr_text, default_text=default_text, size=size, bold=bold, italic=italic, font_name=font_name)


def put_page_number_in(hf_part, align):
    p = hf_part.paragraphs[0] if hf_part.paragraphs else hf_part.add_paragraph()
    p.alignment = align
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    add_xml_field(p, "PAGE", "", size=11)


def enable_auto_update_fields(doc):
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)


def parse_inline_tokens(text: str):
    """State-machine parser untuk **bold**, *italic*, ***bold+italic***, nested **bold *italic***, dan `code`.

    Mengembalikan list tuple: (segment_text, is_bold, is_italic, is_code).
    Menjamin 0 karakter '*' atau '**' mentah bocor ke keluaran dokumen.
    """
    tokens = []
    buf = []
    bold_on = False
    italic_on = False
    i = 0
    n = len(text)

    def _flush():
        if buf:
            tokens.append(("".join(buf), bold_on, italic_on, False))
            buf.clear()

    while i < n:
        # 1. Span kode literal `...` (karakter '*' di dalam backtick dipertahankan apa adanya)
        if text[i] == "`":
            j = text.find("`", i + 1)
            if j != -1:
                _flush()
                tokens.append((text[i + 1 : j], bold_on, False, True))
                i = j + 1
                continue

        # 2. Penanda bintang tiga '***'
        if text.startswith("***", i):
            _flush()
            if bold_on and italic_on:
                italic_on = False
                bold_on = False
                i += 3
            elif (not bold_on) and (not italic_on):
                bold_on = True
                italic_on = True
                i += 3
            elif italic_on:
                # tutup italic dulu (1 bintang), sisakan '**' untuk iterasi berikutnya
                italic_on = False
                i += 1
            else:
                # tutup bold dulu (2 bintang), sisakan '*' untuk iterasi berikutnya
                bold_on = False
                i += 2
            continue

        # 3. Penanda bintang dua '**'
        if text.startswith("**", i):
            _flush()
            bold_on = not bold_on
            i += 2
            continue

        # 4. Penanda bintang tunggal '*'
        if text[i] == "*":
            _flush()
            italic_on = not italic_on
            i += 1
            continue

        buf.append(text[i])
        i += 1

    _flush()
    if bold_on or italic_on:
        raise ValueError(f"Penanda bintang markdown tidak seimbang pada teks: {text!r}")
    return tokens


def strip_markdown_plain(text: str) -> str:
    return "".join(seg for seg, _, _, _ in parse_inline_tokens(text))


class AcademicReportBuilder:
    def __init__(self):
        self.doc = Document()
        enable_auto_update_fields(self.doc)
        self._setup_styles()
        self._init_numbering_definitions()

        self.fig_seq = 0
        self.tbl_seq = 0
        self.bm_counter = 0

        # Rekaman entri untuk membangun TOC, Daftar Tabel, dan Daftar Gambar
        self.toc_entries = []  # list of (level: 1..4, rich_label: str, bookmark_name: str)
        self.lot_entries = []  # list of (seq_num: int, rich_caption: str, bookmark_name: str)
        self.lof_entries = []  # list of (seq_num: int, rich_caption: str, bookmark_name: str)

        self._toc_anchor_para = None
        self._lot_anchor_para = None
        self._lof_anchor_para = None

        # Section 1: Cover (Romawi 'i', nomor halaman tersembunyi)
        s1 = self.doc.sections[0]
        configure_a4_margins(s1)
        s1.different_first_page_header_footer = True
        unlink_all_headers_footers(s1)
        set_pg_num_type(s1, fmt="lowerRoman", start=1)

    def _get_or_create_para_style(self, name: str):
        styles = self.doc.styles
        if name in styles:
            return styles[name]
        return styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)

    def _setup_styles(self):
        styles = self.doc.styles

        # Normal: Times New Roman 12 pt, spasi 1,5, Justify, first-line indent 1,25 cm
        normal = styles["Normal"]
        normal.font.name = "Times New Roman"
        normal.font.size = Pt(12)
        normal.font.color.rgb = BLACK
        set_east_asia_font(normal.element.get_or_add_rPr(), "Times New Roman")
        pf = normal.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        pf.first_line_indent = Cm(1.25)
        pf.space_before = Pt(0)
        pf.space_after = Pt(4)

        # Heading 1: 14 pt Bold KAPITAL, hitam, rata tengah, outlineLvl = 0, keep_with_next
        h1 = self._get_or_create_para_style("Heading 1")
        h1.font.name = "Times New Roman"
        h1.font.size = Pt(14)
        h1.font.bold = True
        h1.font.italic = False
        h1.font.all_caps = True
        h1.font.color.rgb = BLACK
        set_east_asia_font(h1.element.get_or_add_rPr(), "Times New Roman")
        h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        h1.paragraph_format.first_line_indent = Cm(0)
        h1.paragraph_format.space_before = Pt(0)
        h1.paragraph_format.space_after = Pt(14)
        h1.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        h1.paragraph_format.keep_with_next = True
        set_style_outline_lvl(h1, 0)

        # Heading 2: 12 pt Bold, hitam, rata kiri, outlineLvl = 1, keep_with_next
        h2 = self._get_or_create_para_style("Heading 2")
        h2.font.name = "Times New Roman"
        h2.font.size = Pt(12)
        h2.font.bold = True
        h2.font.italic = False
        h2.font.color.rgb = BLACK
        set_east_asia_font(h2.element.get_or_add_rPr(), "Times New Roman")
        h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        h2.paragraph_format.first_line_indent = Cm(0)
        h2.paragraph_format.space_before = Pt(12)
        h2.paragraph_format.space_after = Pt(4)
        h2.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        h2.paragraph_format.keep_with_next = True
        set_style_outline_lvl(h2, 1)

        # Heading 3: 12 pt Bold, hitam, rata kiri, outlineLvl = 2, keep_with_next
        h3 = self._get_or_create_para_style("Heading 3")
        h3.font.name = "Times New Roman"
        h3.font.size = Pt(12)
        h3.font.bold = True
        h3.font.italic = False
        h3.font.color.rgb = BLACK
        set_east_asia_font(h3.element.get_or_add_rPr(), "Times New Roman")
        h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        h3.paragraph_format.first_line_indent = Cm(0)
        h3.paragraph_format.space_before = Pt(8)
        h3.paragraph_format.space_after = Pt(3)
        h3.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        h3.paragraph_format.keep_with_next = True
        set_style_outline_lvl(h3, 2)

        # Heading 4: 12 pt Bold Italic, hitam, rata kiri, outlineLvl = 3, keep_with_next
        h4 = self._get_or_create_para_style("Heading 4")
        h4.font.name = "Times New Roman"
        h4.font.size = Pt(12)
        h4.font.bold = True
        h4.font.italic = True
        h4.font.color.rgb = BLACK
        set_east_asia_font(h4.element.get_or_add_rPr(), "Times New Roman")
        h4.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        h4.paragraph_format.first_line_indent = Cm(0)
        h4.paragraph_format.space_before = Pt(6)
        h4.paragraph_format.space_after = Pt(2)
        h4.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        h4.paragraph_format.keep_with_next = True
        set_style_outline_lvl(h4, 3)

        # List Number & List Bullet built-in styles
        for sname in ("List Number", "List Bullet"):
            lst = self._get_or_create_para_style(sname)
            lst.font.name = "Times New Roman"
            lst.font.size = Pt(12)
            lst.font.color.rgb = BLACK
            set_east_asia_font(lst.element.get_or_add_rPr(), "Times New Roman")
            lst.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            lst.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
            lst.paragraph_format.left_indent = Cm(0.85)
            lst.paragraph_format.first_line_indent = Cm(-0.85)
            lst.paragraph_format.space_before = Pt(0)
            lst.paragraph_format.space_after = Pt(3)

        # Caption style
        cap = self._get_or_create_para_style("Caption")
        cap.font.name = "Times New Roman"
        cap.font.size = Pt(10.5)
        cap.font.italic = False
        cap.font.bold = False
        cap.font.color.rgb = BLACK
        set_east_asia_font(cap.element.get_or_add_rPr(), "Times New Roman")

        # TOC 1..4 & Table of Figures styles agar Word COM memakai Times New Roman hitam rapi
        toc_indents_cm = {1: 0.0, 2: 0.55, 3: 1.10, 4: 1.65}
        for lvl in (1, 2, 3, 4):
            ts = self._get_or_create_para_style(f"TOC {lvl}")
            ts.font.name = "Times New Roman"
            ts.font.size = Pt(11.5)
            ts.font.bold = (lvl == 1)
            ts.font.italic = False
            ts.font.color.rgb = BLACK
            set_east_asia_font(ts.element.get_or_add_rPr(), "Times New Roman")
            ts.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            ts.paragraph_format.left_indent = Cm(toc_indents_cm[lvl])
            ts.paragraph_format.first_line_indent = Cm(0)
            ts.paragraph_format.line_spacing = 1.15
            ts.paragraph_format.space_before = Pt(4 if lvl == 1 else 0)
            ts.paragraph_format.space_after = Pt(2)
            set_paragraph_right_dot_tab(ts.element, RIGHT_TAB_DXA)

        tof = self._get_or_create_para_style("Table of Figures")
        tof.font.name = "Times New Roman"
        tof.font.size = Pt(11)
        tof.font.bold = False
        tof.font.italic = False
        tof.font.color.rgb = BLACK
        set_east_asia_font(tof.element.get_or_add_rPr(), "Times New Roman")
        tof.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        tof.paragraph_format.left_indent = Cm(1.9)
        tof.paragraph_format.first_line_indent = Cm(-1.9)
        tof.paragraph_format.line_spacing = 1.15
        tof.paragraph_format.space_before = Pt(0)
        tof.paragraph_format.space_after = Pt(3)
        set_paragraph_right_dot_tab(tof.element, RIGHT_TAB_DXA)

    # --------------------------------------------------------- OpenXML Numbering
    def _init_numbering_definitions(self):
        """Buat definisi <w:abstractNum> desimal ('%1.') dan bullet ('•') di word/numbering.xml."""
        num_part = self.doc.part.numbering_part
        num_el = num_part.element

        existing_abs = [
            int(el.get(qn("w:abstractNumId")))
            for el in num_el.findall(qn("w:abstractNum"))
            if el.get(qn("w:abstractNumId")) and el.get(qn("w:abstractNumId")).isdigit()
        ]
        base_abs = max(existing_abs, default=10) + 10
        self._abs_decimal_id = base_abs
        self._abs_bullet_id = base_abs + 1

        existing_nums = [
            int(el.get(qn("w:numId")))
            for el in num_el.findall(qn("w:num"))
            if el.get(qn("w:numId")) and el.get(qn("w:numId")).isdigit()
        ]
        self._next_num_id = max(existing_nums, default=10) + 1

        # Sisipkan abstractNum sebelum elemen <w:num> pertama agar urutan skema OpenXML valid
        first_num = num_el.find(qn("w:num"))

        for abs_id, fmt, lvl_txt, font_name in [
            (self._abs_decimal_id, "decimal", "%1.", "Times New Roman"),
            (self._abs_bullet_id, "bullet", "•", "Times New Roman"),
        ]:
            abs_el = OxmlElement("w:abstractNum")
            abs_el.set(qn("w:abstractNumId"), str(abs_id))
            mlt = OxmlElement("w:multiLevelType")
            mlt.set(qn("w:val"), "singleLevel")
            abs_el.append(mlt)

            lvl = OxmlElement("w:lvl")
            lvl.set(qn("w:ilvl"), "0")
            st = OxmlElement("w:start")
            st.set(qn("w:val"), "1")
            nf = OxmlElement("w:numFmt")
            nf.set(qn("w:val"), fmt)
            lt = OxmlElement("w:lvlText")
            lt.set(qn("w:val"), lvl_txt)
            lj = OxmlElement("w:lvlJc")
            lj.set(qn("w:val"), "left")
            lvl.extend([st, nf, lt, lj])

            pPr = OxmlElement("w:pPr")
            ind = OxmlElement("w:ind")
            ind.set(qn("w:left"), HANGING_LIST_DXA)
            ind.set(qn("w:hanging"), HANGING_LIST_DXA)
            pPr.append(ind)
            lvl.append(pPr)

            rPr = OxmlElement("w:rPr")
            set_east_asia_font(rPr, font_name)
            col = OxmlElement("w:color")
            col.set(qn("w:val"), "000000")
            sz = OxmlElement("w:sz")
            sz.set(qn("w:val"), "24")
            szCs = OxmlElement("w:szCs")
            szCs.set(qn("w:val"), "24")
            rPr.extend([col, sz, szCs])
            lvl.append(rPr)

            abs_el.append(lvl)
            if first_num is not None:
                first_num.addprevious(abs_el)
            else:
                num_el.append(abs_el)

        # Buat satu numId bersama untuk bullet list
        self._bullet_num_id = self._allocate_num_instance(self._abs_bullet_id)
        self._active_decimal_num_id = None

    def _allocate_num_instance(self, abstract_num_id: int) -> int:
        num_el = self.doc.part.numbering_part.element
        nid = self._next_num_id
        self._next_num_id += 1

        num = OxmlElement("w:num")
        num.set(qn("w:numId"), str(nid))
        abs_ref = OxmlElement("w:abstractNumId")
        abs_ref.set(qn("w:val"), str(abstract_num_id))
        num.append(abs_ref)

        ovr = OxmlElement("w:lvlOverride")
        ovr.set(qn("w:ilvl"), "0")
        so = OxmlElement("w:startOverride")
        so.set(qn("w:val"), "1")
        ovr.append(so)
        num.append(ovr)

        num_el.append(num)
        return nid

    def _attach_num_pr(self, paragraph, num_id: int, ilvl: int = 0):
        pPr = paragraph._p.get_or_add_pPr()
        old = pPr.find(qn("w:numPr"))
        if old is not None:
            pPr.remove(old)
        numPr = OxmlElement("w:numPr")
        ilvl_el = OxmlElement("w:ilvl")
        ilvl_el.set(qn("w:val"), str(ilvl))
        nid_el = OxmlElement("w:numId")
        nid_el.set(qn("w:val"), str(num_id))
        numPr.extend([ilvl_el, nid_el])
        pPr.append(numPr)

    # --------------------------------------------------------- Bookmark Helper
    def _wrap_paragraph_bookmark(self, paragraph, prefix: str) -> str:
        self.bm_counter += 1
        bm_id = str(self.bm_counter)
        bm_name = f"{prefix}_{self.bm_counter:03d}"

        bm_start = OxmlElement("w:bookmarkStart")
        bm_start.set(qn("w:id"), bm_id)
        bm_start.set(qn("w:name"), bm_name)

        bm_end = OxmlElement("w:bookmarkEnd")
        bm_end.set(qn("w:id"), bm_id)

        p_el = paragraph._p
        pPr = p_el.find(qn("w:pPr"))
        if pPr is not None:
            pPr.addnext(bm_start)
        else:
            p_el.insert(0, bm_start)
        p_el.append(bm_end)
        return bm_name

    # --------------------------------------------------------- Section Control
    def start_front_matter_section(self):
        """Section 2: Angka Romawi kecil (ii, iii, ...) di tengah bawah."""
        self._active_decimal_num_id = None
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        configure_a4_margins(sec)
        sec.different_first_page_header_footer = False
        unlink_all_headers_footers(sec)
        set_pg_num_type(sec, fmt="lowerRoman", start=None)
        put_page_number_in(sec.footer, WD_ALIGN_PARAGRAPH.CENTER)
        return sec

    def start_chapter_section(self, restart_at_one=False):
        """Section Bab / Daftar Pustaka / Lampiran:
        Halaman pertama nomor di tengah bawah; halaman lanjutan di kanan atas."""
        self._active_decimal_num_id = None
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        configure_a4_margins(sec)
        sec.different_first_page_header_footer = True
        unlink_all_headers_footers(sec)
        if restart_at_one:
            set_pg_num_type(sec, fmt="decimal", start=1)
        else:
            set_pg_num_type(sec, fmt="decimal", start=None)
        put_page_number_in(sec.first_page_footer, WD_ALIGN_PARAGRAPH.CENTER)
        put_page_number_in(sec.header, WD_ALIGN_PARAGRAPH.RIGHT)
        return sec

    # --------------------------------------------------------- Rich Text Helper
    def add_rich_runs(self, p, text, size=12, base_bold=False, base_italic=False, color=BLACK, font_name="Times New Roman"):
        for seg, is_b, is_i, is_code in parse_inline_tokens(text):
            if not seg:
                continue
            r = p.add_run(seg)
            if is_code:
                r.font.name = "Consolas"
                r.font.size = Pt(max(9.0, size - 1.5))
                r.bold = base_bold or is_b
                r.italic = False
                r.font.color.rgb = NAVY_RGB
                set_east_asia_font(r._r.get_or_add_rPr(), "Consolas")
            else:
                r.font.name = font_name
                r.font.size = Pt(size)
                r.bold = base_bold or is_b
                r.italic = base_italic or is_i
                r.font.color.rgb = color
                set_east_asia_font(r._r.get_or_add_rPr(), font_name)

    def _append_rich_runs_to_xml_el(self, parent_el, text, size=11.5, base_bold=False, base_italic=False, color_hex="000000"):
        for seg, is_b, is_i, is_code in parse_inline_tokens(text):
            if not seg:
                continue
            if is_code:
                parent_el.append(
                    make_run_element(
                        seg,
                        size=max(9.0, size - 1.2),
                        bold=(base_bold or is_b),
                        italic=False,
                        color_hex=NAVY_HEX,
                        font_name="Consolas",
                    )
                )
            else:
                parent_el.append(
                    make_run_element(
                        seg,
                        size=size,
                        bold=(base_bold or is_b),
                        italic=(base_italic or is_i),
                        color_hex=color_hex,
                        font_name="Times New Roman",
                    )
                )

    # --------------------------------------------------------- Headings & Prose
    def front_heading(self, title_upper, page_break_before=False):
        """Judul halaman bagian awal (mis. KATA PENGANTAR, ABSTRAK) masuk TOC level 1."""
        self._active_decimal_num_id = None
        if page_break_before:
            self.doc.add_page_break()
        p = self.doc.add_paragraph(style="Heading 1")
        label = title_upper.upper()
        self.add_rich_runs(p, label, size=14, base_bold=True)
        bm = self._wrap_paragraph_bookmark(p, "_Toc_H")
        self.toc_entries.append((1, label, bm))
        return p

    def chapter(self, bab_label, title_upper, restart_page_one=False):
        """Buat Section Break baru + Heading 1 dua baris (BAB X \\n JUDUL BAB)."""
        self._active_decimal_num_id = None
        self.start_chapter_section(restart_at_one=restart_page_one)
        p = self.doc.add_paragraph(style="Heading 1")
        b_lbl = bab_label.upper()
        t_lbl = title_upper.upper()
        r1 = p.add_run(b_lbl)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(14)
        r1.bold = True
        r1.font.color.rgb = BLACK
        set_east_asia_font(r1._r.get_or_add_rPr(), "Times New Roman")
        r1.add_break()
        self.add_rich_runs(p, t_lbl, size=14, base_bold=True)
        bm = self._wrap_paragraph_bookmark(p, "_Toc_H")
        self.toc_entries.append((1, f"{b_lbl} {t_lbl}", bm))
        return p

    def unnumbered_major_section(self, title_upper):
        """Section Break baru untuk DAFTAR PUSTAKA atau LAMPIRAN."""
        self._active_decimal_num_id = None
        self.start_chapter_section(restart_at_one=False)
        p = self.doc.add_paragraph(style="Heading 1")
        lbl = title_upper.upper()
        self.add_rich_runs(p, lbl, size=14, base_bold=True)
        bm = self._wrap_paragraph_bookmark(p, "_Toc_H")
        self.toc_entries.append((1, lbl, bm))
        return p

    def h2(self, text):
        self._active_decimal_num_id = None
        p = self.doc.add_paragraph(style="Heading 2")
        self.add_rich_runs(p, text, size=12, base_bold=True)
        bm = self._wrap_paragraph_bookmark(p, "_Toc_H")
        self.toc_entries.append((2, text, bm))
        return p

    def h3(self, text):
        self._active_decimal_num_id = None
        p = self.doc.add_paragraph(style="Heading 3")
        self.add_rich_runs(p, text, size=12, base_bold=True)
        bm = self._wrap_paragraph_bookmark(p, "_Toc_H")
        self.toc_entries.append((3, text, bm))
        return p

    def h4(self, text):
        self._active_decimal_num_id = None
        p = self.doc.add_paragraph(style="Heading 4")
        self.add_rich_runs(p, text, size=12, base_bold=True, base_italic=True)
        bm = self._wrap_paragraph_bookmark(p, "_Toc_H")
        self.toc_entries.append((4, text, bm))
        return p

    def para(self, text, indent=True, spacing=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12, space_after=4):
        self._active_decimal_num_id = None
        p = self.doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.first_line_indent = Cm(1.25) if indent else Cm(0)
        if spacing == 1.5:
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        else:
            p.paragraph_format.line_spacing = spacing
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        self.add_rich_runs(p, text, size=size)
        return p

    def bullet(self, text, num_prefix=None, size=12, spacing=1.5):
        """Daftar bernomor otomatis (OpenXML List Number + w:numPr) bila num_prefix menyerupai angka ('1.'),
        atau daftar butir (OpenXML List Bullet + w:numPr) bila num_prefix None / '•'."""
        is_numbered = bool(num_prefix and num_prefix.rstrip(".").isdigit())
        style_name = "List Number" if is_numbered else "List Bullet"
        p = self.doc.add_paragraph(style=style_name)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.85)
        p.paragraph_format.first_line_indent = Cm(-0.85)
        if spacing == 1.5:
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        else:
            p.paragraph_format.line_spacing = spacing
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)

        if is_numbered:
            if num_prefix.rstrip(".") == "1" or self._active_decimal_num_id is None:
                self._active_decimal_num_id = self._allocate_num_instance(self._abs_decimal_id)
            self._attach_num_pr(p, self._active_decimal_num_id, ilvl=0)
        else:
            self._active_decimal_num_id = None
            self._attach_num_pr(p, self._bullet_num_id, ilvl=0)

        self.add_rich_runs(p, text, size=size)
        return p

    def numbered_list(self, items, size=12, spacing=1.5):
        """Helper eksplisit untuk daftar bernomor 1..N memakai List Number + w:numbering."""
        self._active_decimal_num_id = self._allocate_num_instance(self._abs_decimal_id)
        for item in items:
            p = self.doc.add_paragraph(style="List Number")
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.85)
            p.paragraph_format.first_line_indent = Cm(-0.85)
            if spacing == 1.5:
                p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
            else:
                p.paragraph_format.line_spacing = spacing
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(3)
            self._attach_num_pr(p, self._active_decimal_num_id, ilvl=0)
            self.add_rich_runs(p, item, size=size)
        self._active_decimal_num_id = None

    def formula_box(self, formula_lines, note=None):
        """Blok persamaan matematis rata tengah yang rapi."""
        self._active_decimal_num_id = None
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.25
        if isinstance(formula_lines, str):
            formula_lines = [formula_lines]
        for idx, fl in enumerate(formula_lines):
            if idx > 0:
                p.add_run().add_break()
            self.add_rich_runs(p, fl, size=11.5, base_italic=True)
        if note:
            self.para(note, indent=False, size=11, space_after=6)

    # --------------------------------------------------------- Placeholders & Builder for Hyperlinked TOC / LOT / LOF
    def place_toc_anchor(self):
        self._toc_anchor_para = self.doc.add_paragraph()

    def place_lot_anchor(self):
        self._lot_anchor_para = self.doc.add_paragraph()

    def place_lof_anchor(self):
        self._lof_anchor_para = self.doc.add_paragraph()

    def _build_hyperlinked_index_block(self, anchor_para, toc_instr: str, rows_spec):
        """Ganti anchor_para dengan blok entri ber-hyperlink di dalam field TOC kompleks.

        rows_spec: list of dict {
            'style': str,
            'left_cm': float,
            'hanging_cm': float,
            'bold': bool,
            'size': float,
            'space_before': float,
            'prefix_bold': str | None,   # mis. 'Tabel 1  ' atau 'Gambar 1  '
            'rich_text': str,
            'bookmark': str,
        }
        """
        if anchor_para is None or not rows_spec:
            return

        anchor_el = anchor_para._p
        total = len(rows_spec)

        for idx, spec in enumerate(rows_spec):
            p = self.doc.add_paragraph(style=spec["style"])
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Cm(spec["left_cm"])
            p.paragraph_format.first_line_indent = Cm(-spec["hanging_cm"]) if spec["hanging_cm"] else Cm(0)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(spec["space_before"])
            p.paragraph_format.space_after = Pt(2.5)
            set_paragraph_right_dot_tab(p._p, RIGHT_TAB_DXA)

            p_el = p._p

            # Pembuka field TOC pada paragraf pertama
            if idx == 0:
                r_b = make_run_element(None, size=spec["size"])
                fb = OxmlElement("w:fldChar")
                fb.set(qn("w:fldCharType"), "begin")
                r_b.append(fb)
                p_el.append(r_b)

                r_i = make_run_element(None, size=spec["size"])
                ins = OxmlElement("w:instrText")
                ins.set(qn("xml:space"), "preserve")
                ins.text = f" {toc_instr} "
                r_i.append(ins)
                p_el.append(r_i)

                r_s = make_run_element(None, size=spec["size"])
                fs = OxmlElement("w:fldChar")
                fs.set(qn("w:fldCharType"), "separate")
                r_s.append(fs)
                p_el.append(r_s)

            # Elemen <w:hyperlink w:anchor="bm" w:history="1">
            hl = OxmlElement("w:hyperlink")
            hl.set(qn("w:anchor"), spec["bookmark"])
            hl.set(qn("w:history"), "1")

            if spec.get("prefix_bold"):
                hl.append(
                    make_run_element(
                        spec["prefix_bold"],
                        size=spec["size"],
                        bold=True,
                        italic=False,
                        color_hex="000000",
                    )
                )

            self._append_rich_runs_to_xml_el(
                hl,
                spec["rich_text"],
                size=spec["size"],
                base_bold=spec["bold"],
                base_italic=False,
                color_hex="000000",
            )

            # Tab leader titik-titik menuju tepi kanan 14,0 cm
            r_tab = make_run_element(None, size=spec["size"], bold=spec["bold"])
            r_tab.append(OxmlElement("w:tab"))
            hl.append(r_tab)

            # Field nomor halaman otomatis PAGEREF <bookmark> \h
            append_complex_field(
                hl,
                f"PAGEREF {spec['bookmark']} \\h",
                default_text="1",
                size=spec["size"],
                bold=spec["bold"],
                italic=False,
                color_hex="000000",
            )

            p_el.append(hl)

            # Penutup field TOC pada paragraf terakhir
            if idx == total - 1:
                r_e = make_run_element(None, size=spec["size"])
                fe = OxmlElement("w:fldChar")
                fe.set(qn("w:fldCharType"), "end")
                r_e.append(fe)
                p_el.append(r_e)

            # Pindahkan paragraf tepat sebelum anchor_el
            anchor_el.addprevious(p_el)

        # Hapus paragraf jangkar kosong
        anchor_el.getparent().remove(anchor_el)

    def finalize_all_indices(self):
        """Bangun isi DAFTAR ISI, DAFTAR TABEL, dan DAFTAR GAMBAR lengkap dengan hyperlink & PAGEREF."""
        toc_indents = {1: 0.0, 2: 0.55, 3: 1.10, 4: 1.65}
        toc_rows = []
        for lvl, rich_lbl, bm in self.toc_entries:
            lvl_clamped = min(max(lvl, 1), 4)
            toc_rows.append(
                {
                    "style": f"TOC {lvl_clamped}",
                    "left_cm": toc_indents[lvl_clamped],
                    "hanging_cm": 0.0,
                    "bold": (lvl_clamped == 1),
                    "size": 11.5,
                    "space_before": 4.0 if lvl_clamped == 1 else 0.0,
                    "prefix_bold": None,
                    "rich_text": rich_lbl,
                    "bookmark": bm,
                }
            )
        self._build_hyperlinked_index_block(
            self._toc_anchor_para,
            r'TOC \o "1-4" \h \z \u',
            toc_rows,
        )

        lot_rows = []
        for num, rich_cap, bm in self.lot_entries:
            lot_rows.append(
                {
                    "style": "Table of Figures",
                    "left_cm": 1.85,
                    "hanging_cm": 1.85,
                    "bold": False,
                    "size": 11.0,
                    "space_before": 0.0,
                    "prefix_bold": f"Tabel {num}  ",
                    "rich_text": rich_cap,
                    "bookmark": bm,
                }
            )
        self._build_hyperlinked_index_block(
            self._lot_anchor_para,
            r'TOC \h \z \c "Tabel"',
            lot_rows,
        )

        lof_rows = []
        for num, rich_cap, bm in self.lof_entries:
            lof_rows.append(
                {
                    "style": "Table of Figures",
                    "left_cm": 2.15,
                    "hanging_cm": 2.15,
                    "bold": False,
                    "size": 11.0,
                    "space_before": 0.0,
                    "prefix_bold": f"Gambar {num}  ",
                    "rich_text": rich_cap,
                    "bookmark": bm,
                }
            )
        self._build_hyperlinked_index_block(
            self._lof_anchor_para,
            r'TOC \h \z \c "Gambar"',
            lof_rows,
        )

    # --------------------------------------------------------- Tables
    def _set_cell_shading(self, cell, hex_color):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), hex_color)
        tcPr.append(shd)

    def _set_cell_margins(self, cell, top=75, bottom=75, left=100, right=100):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement("w:tcMar")
        for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
            node = OxmlElement(f"w:{side}")
            node.set(qn("w:w"), str(val))
            node.set(qn("w:type"), "dxa")
            tcMar.append(node)
        tcPr.append(tcMar)

    def _set_cell_borders(self, cell, top=None, bottom=None, left=None, right=None):
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = OxmlElement("w:tcBorders")
        for side, spec in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
            if spec is None:
                continue
            val, sz, col = spec
            b = OxmlElement(f"w:{side}")
            b.set(qn("w:val"), val)
            b.set(qn("w:sz"), str(sz))
            b.set(qn("w:space"), "0")
            b.set(qn("w:color"), col)
            tcBorders.append(b)
        tcPr.append(tcBorders)

    def _mark_row_cant_split(self, row, is_header=False):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if is_header:
            trPr.append(OxmlElement("w:tblHeader"))

    def add_table_caption(self, title_text):
        self._active_decimal_num_id = None
        self.tbl_seq += 1
        p = self.doc.add_paragraph(style="Caption")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True

        r0 = p.add_run("Tabel ")
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(10.5)
        r0.bold = True
        set_east_asia_font(r0._r.get_or_add_rPr(), "Times New Roman")

        add_xml_field(p, r"SEQ Tabel \* ARABIC", str(self.tbl_seq), size=10.5, bold=True)

        r1 = p.add_run(" ")
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(10.5)
        r1.bold = True
        set_east_asia_font(r1._r.get_or_add_rPr(), "Times New Roman")

        self.add_rich_runs(p, title_text, size=10.5)
        bm = self._wrap_paragraph_bookmark(p, "_Toc_Tbl")
        self.lot_entries.append((self.tbl_seq, title_text, bm))
        return p

    def add_academic_table(self, caption, headers, rows, col_widths_cm=None, font_size=10.0, alignments=None):
        """Tabel terbuka akademik dengan caption di atas, Repeat Header Rows, dan cantSplit."""
        self.add_table_caption(caption)

        ncols = len(headers)
        if col_widths_cm is None:
            col_widths_cm = [14.0 / ncols] * ncols

        tbl = self.doc.add_table(rows=1 + len(rows), cols=ncols)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False

        hdr_row = tbl.rows[0]
        self._mark_row_cant_split(hdr_row, is_header=True)
        for j, htxt in enumerate(headers):
            cell = hdr_row.cells[j]
            cell.width = Cm(col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            self._set_cell_shading(cell, HEADER_FILL)
            self._set_cell_margins(cell, top=85, bottom=85, left=95, right=95)
            self._set_cell_borders(
                cell,
                top=("single", "12", NAVY_HEX),
                bottom=("single", "8", NAVY_HEX),
                left=("none", "0", "auto"),
                right=("none", "0", "auto"),
            )
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (not alignments or alignments[j] == "center") else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            self.add_rich_runs(p, htxt, size=font_size, base_bold=True, color=NAVY_RGB)

        last_idx = len(rows) - 1
        for i, rdata in enumerate(rows):
            row = tbl.rows[i + 1]
            self._mark_row_cant_split(row, is_header=False)
            is_last = (i == last_idx)
            for j, val in enumerate(rdata):
                cell = row.cells[j]
                cell.width = Cm(col_widths_cm[j])
                cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
                if i % 2 == 1:
                    self._set_cell_shading(cell, "FAFCFE")
                self._set_cell_margins(cell, top=65, bottom=65, left=95, right=95)
                self._set_cell_borders(
                    cell,
                    top=("none", "0", "auto"),
                    bottom=("single", "12" if is_last else "4", NAVY_HEX if is_last else BORDER_SUBTLE),
                    left=("none", "0", "auto"),
                    right=("none", "0", "auto"),
                )
                p = cell.paragraphs[0]
                if alignments and j < len(alignments):
                    al = {"center": WD_ALIGN_PARAGRAPH.CENTER, "right": WD_ALIGN_PARAGRAPH.RIGHT}.get(
                        alignments[j], WD_ALIGN_PARAGRAPH.LEFT
                    )
                else:
                    al = WD_ALIGN_PARAGRAPH.LEFT
                p.alignment = al
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.line_spacing = 1.05
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                self.add_rich_runs(p, str(val), size=font_size)

        sp = self.doc.add_paragraph()
        sp.paragraph_format.first_line_indent = Cm(0)
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(4)
        sp.paragraph_format.line_spacing = 1.0
        return tbl

    # --------------------------------------------------------- Code & Figures
    def add_code_block(self, code_text, title=None):
        self._active_decimal_num_id = None
        tbl = self.doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        row = tbl.rows[0]
        self._mark_row_cant_split(row, is_header=False)
        cell = row.cells[0]
        cell.width = Cm(14.0)
        self._set_cell_shading(cell, CODE_FILL)
        self._set_cell_margins(cell, top=100, bottom=100, left=150, right=120)
        self._set_cell_borders(
            cell,
            top=("single", "4", BORDER_SUBTLE),
            bottom=("single", "4", BORDER_SUBTLE),
            right=("single", "4", BORDER_SUBTLE),
            left=("single", "24", NAVY_HEX),
        )
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.08
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        if title:
            rt = p.add_run(title + "\n")
            rt.font.name = "Consolas"
            rt.font.size = Pt(9.5)
            rt.bold = True
            rt.font.color.rgb = NAVY_RGB
            set_east_asia_font(rt._r.get_or_add_rPr(), "Consolas")
        r = p.add_run(code_text.strip("\n"))
        r.font.name = "Consolas"
        r.font.size = Pt(9.5)
        r.font.color.rgb = BLACK
        set_east_asia_font(r._r.get_or_add_rPr(), "Consolas")

        sp = self.doc.add_paragraph()
        sp.paragraph_format.first_line_indent = Cm(0)
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(4)
        sp.paragraph_format.line_spacing = 1.0

    def add_figure_caption(self, title_text):
        self._active_decimal_num_id = None
        self.fig_seq += 1
        p = self.doc.add_paragraph(style="Caption")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(10)

        r0 = p.add_run("Gambar ")
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(10.5)
        r0.bold = True
        set_east_asia_font(r0._r.get_or_add_rPr(), "Times New Roman")

        add_xml_field(p, r"SEQ Gambar \* ARABIC", str(self.fig_seq), size=10.5, bold=True)

        r1 = p.add_run(" ")
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(10.5)
        r1.bold = True
        set_east_asia_font(r1._r.get_or_add_rPr(), "Times New Roman")

        self.add_rich_runs(p, title_text, size=10.5)
        bm = self._wrap_paragraph_bookmark(p, "_Toc_Fig")
        self.lof_entries.append((self.fig_seq, title_text, bm))
        return p

    def add_image_figure(self, img_path, caption, max_width_cm=14.0, max_height_cm=16.2):
        """Sisipkan gambar PNG dengan skala proporsional + caption di bawahnya."""
        self._active_decimal_num_id = None
        if not os.path.exists(img_path):
            raise FileNotFoundError(f"Gambar tidak ditemukan: {img_path}")
        with Image.open(img_path) as im:
            px_w, px_h = im.size
        aspect = px_h / float(px_w)
        w_cm = max_width_cm
        h_cm = w_cm * aspect
        if h_cm > max_height_cm:
            h_cm = max_height_cm
            w_cm = h_cm / aspect

        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.keep_with_next = True
        run = p.add_run()
        run.add_picture(img_path, width=Cm(w_cm))
        self.add_figure_caption(caption)

    def add_placeholder_figure(self, box_title, instructions, caption, height_hint_lines=3):
        """Kotak placeholder berbingkai putus-putus untuk tangkapan layar yang ditempel manual."""
        self._active_decimal_num_id = None
        tbl = self.doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        row = tbl.rows[0]
        self._mark_row_cant_split(row, is_header=False)
        cell = row.cells[0]
        cell.width = Cm(14.0)
        self._set_cell_shading(cell, PLACEHOLDER_FILL)
        self._set_cell_margins(cell, top=180, bottom=180, left=180, right=180)
        self._set_cell_borders(
            cell,
            top=("dashed", "10", MUTED_HEX),
            bottom=("dashed", "10", MUTED_HEX),
            left=("dashed", "10", MUTED_HEX),
            right=("dashed", "10", MUTED_HEX),
        )

        p0 = cell.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.first_line_indent = Cm(0)
        p0.paragraph_format.line_spacing = 1.15
        p0.paragraph_format.space_before = Pt(4)
        p0.paragraph_format.space_after = Pt(4)
        self.add_rich_runs(p0, f"[ PLACEHOLDER TANGKAPAN LAYAR — {box_title} ]", size=10.5, base_bold=True, color=NAVY_RGB)

        for _ in range(max(1, height_hint_lines - 1)):
            pb = cell.add_paragraph()
            pb.paragraph_format.first_line_indent = Cm(0)
            pb.paragraph_format.space_before = Pt(0)
            pb.paragraph_format.space_after = Pt(0)
            pb.paragraph_format.line_spacing = 0.8

        p1 = cell.add_paragraph()
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.first_line_indent = Cm(0)
        p1.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.space_before = Pt(2)
        p1.paragraph_format.space_after = Pt(4)
        self.add_rich_runs(p1, instructions, size=9.8, color=MUTED_RGB)

        p1.paragraph_format.keep_with_next = True
        self.add_figure_caption(caption)

    def save(self, out_path):
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        self.doc.save(out_path)
