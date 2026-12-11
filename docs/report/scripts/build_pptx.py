"""
build_pptx.py — Generator Presentasi Akhir Proyek SIAKAR (MPPL 2026)
Kelompok 9 | Kelas D4RPL.2C — Politeknik Negeri Indramayu

Menghasilkan: docs/report/Presentasi_Akhir_SIAKAR_Kelompok_9.pptx
- Mempertahankan identitas visual, ukuran kanvas 20 x 11.25 inci (16:9), palet warna
  (#FFFEF2, #1E1E49, #338F4A, #CFDDD2, #F1F7EF, #FFFFFF), ilustrasi vektor SVG, serta
  font tertanam (Open Sauce Bold, DM Sans, DM Sans Bold) dari Presentasi_SIAKAR_Kelompok_9.pptx
  TANPA menimpa berkas lama.
- Menyelaraskan 100% konten, metrik AI, skema 12 tabel, pengujian otomatis, dan 8 skenario UAT
  dengan Laporan_Akhir_MPPL_SIAKAR.docx dan kode aktual repositori.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Emu, Inches, Pt


SCRIPT_DIR = Path(__file__).resolve().parent
REPORT_DIR = SCRIPT_DIR.parent
REPO_ROOT = REPORT_DIR.parent.parent

REF_PPTX = REPORT_DIR / "Presentasi_SIAKAR_Kelompok_9.pptx"
OUT_PPTX = REPORT_DIR / "Presentasi_Akhir_SIAKAR_Kelompok_9.pptx"
DIAG_DIR = REPORT_DIR / "diagrams"
ML_REPORTS_DIR = REPO_ROOT / "ml" / "reports"

# Palet Warna Identitas Visual SIAKAR (DESIGN.md §6 & Presentasi Acuan)
C_BG = RGBColor(0xFF, 0xFE, 0xF2)          # #FFFEF2 Warm Ivory Canvas
C_NAVY = RGBColor(0x1E, 0x1E, 0x49)        # #1E1E49 Primary Deep Navy
C_GREEN = RGBColor(0x33, 0x8F, 0x4A)       # #338F4A Primary Forest Green
C_GREEN_DARK = RGBColor(0x23, 0x6B, 0x36)  # #236B36 Deep Accent Green
C_BORDER = RGBColor(0xCF, 0xDD, 0xD2)      # #CFDDD2 Soft Sage Card/Table Border
C_MINT = RGBColor(0xF1, 0xF7, 0xEF)        # #F1F7EF Alternating Row / Soft Tint
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)       # #FFFFFF Pure White Card
C_BLACK = RGBColor(0x0F, 0x17, 0x2A)       # #0F172A Body Slate/Black
C_MUTED = RGBColor(0x47, 0x55, 0x69)       # #475569 Secondary Caption Slate
C_AMBER_BG = RGBColor(0xFE, 0xF3, 0xC7)    # #FEF3C7 Soft Amber Badge
C_AMBER_TXT = RGBColor(0x92, 0x40, 0x0E)   # #92400E Amber Text
C_RED_BG = RGBColor(0xFE, 0xE2, 0xE2)      # #FEE2E2 Out-of-scope soft red tint
C_RED_TXT = RGBColor(0x99, 0x1B, 0x1B)     # #991B1B Out-of-scope dark red

FONT_HEADING = "Open Sauce Bold"
FONT_BODY = "DM Sans"
FONT_BOLD = "DM Sans Bold"

TOTAL_SLIDES = 21


# =============================================================================
# UTILITAS XML & PEMINJAMAN ELEMEN VEKTOR DARI TEMPLATE ACUAN
# =============================================================================
class VectorAssetVault:
    """Menyimpan elemen XML vektor (SVG/PNG dekoratif) dari PPTX acuan beserta ImagePart-nya."""

    def __init__(self, prs: Presentation) -> None:
        self._assets: Dict[str, Tuple[Any, Dict[str, Tuple[Any, str]]]] = {}
        self._id_counter = 900

        # Slide 1: Cover assets
        s1 = prs.slides[0]
        self._capture("cover_illust", s1, s1.shapes[0])       # image1.svg (x=10.41, y=2.30)
        self._capture("white_arrow", s1, s1.shapes[2])        # image2.svg (x=1.38, y=4.85)
        self._capture("top_dots", s1, s1.shapes[8])           # image3.svg (x=8.46, y=0.70)
        self._capture("bottom_grid", s1, s1.shapes[9])        # image4.png (x=0.00, y=10.08)

        # Slide 3: Problem illustration
        s3 = prs.slides[2]
        self._capture("problem_illust", s3, s3.shapes[1])     # image7.svg (x=0.92, y=2.31)

        # Slide 4: Standard green circle-arrow icon
        s4 = prs.slides[3]
        self._capture("green_arrow", s4, s4.shapes[0])        # image5.svg (x=1.12, y=2.00)

        # Slide 21: Closing Q&A assets
        s21 = prs.slides[20]
        self._capture("question_bubble", s21, s21.shapes[1])  # image15.svg (x=15.27, y=0.44)
        self._capture("closing_illust", s21, s21.shapes[2])   # image16.svg (x=10.83, y=3.33)

    def _capture(self, key: str, slide: Any, shape: Any) -> None:
        el = copy.deepcopy(shape._element)
        rel_map: Dict[str, Tuple[Any, str]] = {}
        for node in el.xpath(".//*[@r:embed]"):
            rid = node.get(qn("r:embed"))
            if rid and rid not in rel_map:
                rel = slide.part.rels[rid]
                rel_map[rid] = (rel.target_part, rel.reltype)
        self._assets[key] = (el, rel_map)

    def place(
        self,
        key: str,
        dst_slide: Any,
        x_in: Optional[float] = None,
        y_in: Optional[float] = None,
        w_in: Optional[float] = None,
        h_in: Optional[float] = None,
    ) -> Any:
        base_el, rel_map = self._assets[key]
        el = copy.deepcopy(base_el)

        # Petakan ulang seluruh r:embed (termasuk asvg:svgBlip) ke SlidePart tujuan
        rid_remap: Dict[str, str] = {}
        for old_rid, (target_part, reltype) in rel_map.items():
            rid_remap[old_rid] = dst_slide.part.relate_to(target_part, reltype)

        for node in el.xpath(".//*[@r:embed]"):
            old_rid = node.get(qn("r:embed"))
            if old_rid in rid_remap:
                node.set(qn("r:embed"), rid_remap[old_rid])

        # Beri ID unik pada cNvPr
        for cnv in el.xpath(".//*[local-name()='cNvPr']"):
            self._id_counter += 1
            cnv.set("id", str(self._id_counter))

        if any(v is not None for v in (x_in, y_in, w_in, h_in)):
            xfrms = el.xpath(".//*[local-name()='spPr']/*[local-name()='xfrm']")
            if xfrms:
                xfrm = xfrms[0]
                off = xfrm.find(qn("a:off"))
                ext = xfrm.find(qn("a:ext"))
                if off is not None:
                    if x_in is not None:
                        off.set("x", str(int(Inches(x_in))))
                    if y_in is not None:
                        off.set("y", str(int(Inches(y_in))))
                if ext is not None:
                    if w_in is not None:
                        ext.set("cx", str(int(Inches(w_in))))
                    if h_in is not None:
                        ext.set("cy", str(int(Inches(h_in))))

        dst_slide.shapes._spTree.append(el)
        return el


def clear_existing_slides(prs: Presentation) -> None:
    """Hapus seluruh 21 slide lama beserta relasinya agar hanya slide baru yang tersimpan."""
    sld_id_lst = prs.slides._sldIdLst
    for sld_id in list(sld_id_lst):
        rid = sld_id.get(qn("r:id"))
        if rid:
            prs.part.drop_rel(rid)
        sld_id_lst.remove(sld_id)


def set_slide_background(slide: Any, color: RGBColor = C_BG) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def set_cell_border(cell: Any, border_hex: str = "CFDDD2", width_emu: int = 12700) -> None:
    """Atur garis tepi tipis seragam pada sel tabel PowerPoint."""
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
        ln = OxmlElement(tag)
        ln.set("w", str(width_emu))
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solid = OxmlElement("a:solidFill")
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", border_hex)
        solid.append(srgb)
        ln.append(solid)
        tcPr.append(ln)


# =============================================================================
# KOMPONEN TATA LETAK & TIPOGRAFI SLIDE KONSISTEN
# =============================================================================
def add_textbox(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str = "",
    font_name: str = FONT_BODY,
    font_size: float = 18.0,
    color: RGBColor = C_NAVY,
    bold: bool = False,
    italic: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
    line_spacing: float = 1.20,
    margins: Tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0),
) -> Any:
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margins[0])
    tf.margin_top = Inches(margins[1])
    tf.margin_right = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])

    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    if text:
        run = p.add_run()
        run.text = text
        run.font.name = font_name
        run.font.size = Pt(font_size)
        run.font.color.rgb = color
        run.font.bold = bold
        run.font.italic = italic
    return tb


def add_rich_paragraphs(
    tf: Any,
    items: Sequence[Sequence[Tuple[str, str, float, RGBColor, bool, bool]]],
    space_after_pt: float = 7.0,
    line_spacing: float = 1.18,
    align: PP_ALIGN = PP_ALIGN.LEFT,
) -> None:
    """Isi text_frame dengan daftar paragraf yang masing-masing terdiri atas beberapa run kaya."""
    for idx, runs_spec in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after_pt if idx < len(items) - 1 else 0)
        for txt, fname, fsize, fcolor, fbold, fital in runs_spec:
            r = p.add_run()
            r.text = txt
            r.font.name = fname
            r.font.size = Pt(fsize)
            r.font.color.rgb = fcolor
            r.font.bold = fbold
            r.font.italic = fital


def add_rounded_card(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    fill_color: RGBColor = C_WHITE,
    border_color: Optional[RGBColor] = C_BORDER,
    border_pt: float = 1.25,
    radius: float = 0.035,
    dash_style: Optional[MSO_LINE_DASH_STYLE] = None,
) -> Any:
    sh = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(w),
        Inches(h),
    )
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if border_color is not None:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
        if dash_style is not None:
            sh.line.dash_style = dash_style
    else:
        sh.line.fill.background()
    return sh


def add_slide_badge(slide: Any, slide_no: int) -> None:
    pill = add_rounded_card(
        slide,
        x=17.78,
        y=0.66,
        w=1.10,
        h=0.46,
        fill_color=C_MINT,
        border_color=C_BORDER,
        border_pt=1.0,
        radius=0.35,
    )
    tf = pill.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = f"{slide_no:02d} / {TOTAL_SLIDES}"
    r.font.name = FONT_BOLD
    r.font.size = Pt(14.5)
    r.font.color.rgb = C_NAVY
    r.font.bold = True


def init_standard_slide(
    prs: Presentation,
    layout: Any,
    vault: VectorAssetVault,
    slide_no: int,
    title: str,
    subtitle: str,
    compact_header: bool = False,
) -> Any:
    """Buat slide konten berlatar #FFFEF2 dengan pita grid bawah & header konsisten."""
    slide = prs.slides.add_slide(layout)
    set_slide_background(slide, C_BG)
    vault.place("bottom_grid", slide)
    add_slide_badge(slide, slide_no)

    if compact_header:
        # Pola B (seperti Slide 14 acuan): judul kiri + subjudul hijau kanan sebaris agar ruang diagram maksimal
        add_textbox(
            slide,
            x=1.12,
            y=0.52,
            w=10.85,
            h=0.96,
            text=title,
            font_name=FONT_HEADING,
            font_size=35.5 if len(title) > 33 else 38.0,
            color=C_NAVY,
            bold=True,
            anchor=MSO_ANCHOR.MIDDLE,
        )
        add_textbox(
            slide,
            x=11.95,
            y=0.54,
            w=5.65,
            h=0.92,
            text=subtitle,
            font_name=FONT_BOLD,
            font_size=19.5,
            color=C_GREEN,
            bold=True,
            align=PP_ALIGN.RIGHT,
            anchor=MSO_ANCHOR.MIDDLE,
        )
    else:
        # Pola A (seperti Slide 4 & 5 acuan): judul besar + ikon panah lingkaran hijau + subjudul
        add_textbox(
            slide,
            x=1.12,
            y=0.58,
            w=16.45,
            h=1.08,
            text=title,
            font_name=FONT_HEADING,
            font_size=46.0,
            color=C_NAVY,
            bold=True,
            anchor=MSO_ANCHOR.MIDDLE,
        )
        vault.place("green_arrow", slide, x_in=1.12, y_in=1.80, w_in=0.62, h_in=0.62)
        add_textbox(
            slide,
            x=1.94,
            y=1.80,
            w=16.80,
            h=0.62,
            text=subtitle,
            font_name=FONT_BOLD,
            font_size=23.0,
            color=C_NAVY,
            bold=True,
            anchor=MSO_ANCHOR.MIDDLE,
        )

    return slide


def add_contained_picture(
    slide: Any,
    img_path: Path,
    box_x: float,
    box_y: float,
    box_w: float,
    box_h: float,
    pad: float = 0.14,
    with_card: bool = True,
    caption: Optional[str] = None,
) -> Any:
    """Sisipkan gambar PNG dengan menjaga aspect ratio asli 100% di tengah kotak putih."""
    if not img_path.exists():
        raise FileNotFoundError(f"Gambar tidak ditemukan: {img_path}")

    if with_card:
        add_rounded_card(slide, box_x, box_y, box_w, box_h, fill_color=C_WHITE, border_color=C_BORDER, border_pt=1.25, radius=0.02)

    cap_h = 0.42 if caption else 0.0
    avail_w = max(0.5, box_w - 2 * pad)
    avail_h = max(0.5, box_h - 2 * pad - cap_h)

    with Image.open(img_path) as im:
        px_w, px_h = im.size

    scale = min(avail_w / float(px_w), avail_h / float(px_h))
    disp_w = px_w * scale
    disp_h = px_h * scale

    pic_x = box_x + (box_w - disp_w) / 2.0
    pic_y = box_y + pad + (avail_h - disp_h) / 2.0

    pic = slide.shapes.add_picture(
        str(img_path),
        Inches(pic_x),
        Inches(pic_y),
        width=Inches(disp_w),
        height=Inches(disp_h),
    )

    if caption:
        add_textbox(
            slide,
            x=box_x + 0.16,
            y=box_y + box_h - cap_h - 0.04,
            w=box_w - 0.32,
            h=cap_h,
            text=caption,
            font_name=FONT_BOLD,
            font_size=14.5,
            color=C_MUTED,
            bold=True,
            align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE,
        )
    return pic


def add_styled_table(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Sequence[float],
    font_size: float = 16.0,
    header_size: float = 17.0,
    alignments: Optional[Sequence[PP_ALIGN]] = None,
    bold_cols: Sequence[int] = (0,),
    highlight_last_row: bool = False,
    cell_pad_x: float = 0.14,
) -> Any:
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    tbl.first_row = False
    tbl.horz_banding = False

    for c_idx, cw in enumerate(col_widths):
        tbl.columns[c_idx].width = Inches(cw)

    row_h = h / float(n_rows)
    tbl.rows[0].height = Inches(max(row_h * 0.95, 0.56))
    for r_idx in range(1, n_rows):
        tbl.rows[r_idx].height = Inches((h - tbl.rows[0].height.inches) / max(1, len(rows)))

    # Header row
    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(cell_pad_x)
        cell.margin_right = Inches(cell_pad_x)
        cell.margin_top = Inches(0.06)
        cell.margin_bottom = Inches(0.06)
        set_cell_border(cell, "1E1E49", 12700)

        p = cell.text_frame.paragraphs[0]
        p.alignment = alignments[c_idx] if alignments else (PP_ALIGN.CENTER if c_idx == 0 else PP_ALIGN.LEFT)
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_BOLD
        r.font.size = Pt(header_size)
        r.font.color.rgb = C_WHITE
        r.font.bold = True

    # Data rows
    for r_i, row_vals in enumerate(rows):
        is_hl = highlight_last_row and (r_i == len(rows) - 1)
        bg_rgb = RGBColor(0xE3, 0xF5, 0xE8) if is_hl else (C_WHITE if r_i % 2 == 0 else C_MINT)
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_i + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_rgb
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.14)
            cell.margin_right = Inches(0.14)
            cell.margin_top = Inches(0.05)
            cell.margin_bottom = Inches(0.05)
            set_cell_border(cell, "338F4A" if is_hl else "CFDDD2", 15875 if is_hl else 12700)

            p = cell.text_frame.paragraphs[0]
            p.alignment = alignments[c_idx] if alignments else PP_ALIGN.LEFT
            p.line_spacing = 1.12
            r = p.add_run()
            r.text = val
            is_b = is_hl or (c_idx in bold_cols)
            r.font.name = FONT_BOLD if is_b else FONT_BODY
            r.font.size = Pt(font_size)
            r.font.color.rgb = C_GREEN_DARK if is_hl else C_NAVY
            r.font.bold = is_b

    return tbl_shape


def add_solid_feature_card(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    bg_color: RGBColor,
    title: str,
    body: str,
    badge: Optional[str] = None,
    title_size: float = 22.0,
    body_size: float = 16.5,
) -> None:
    is_light = bg_color in (C_WHITE, C_MINT)
    add_rounded_card(
        slide,
        x,
        y,
        w,
        h,
        fill_color=bg_color,
        border_color=C_BORDER if is_light else None,
        border_pt=1.25,
        radius=0.04,
    )

    t_clr = C_NAVY if is_light else C_WHITE
    b_clr = C_BLACK if is_light else RGBColor(0xF1, 0xF5, 0xF9)

    top_cursor = y + 0.22
    if badge:
        pill_bg = C_MINT if is_light else (C_GREEN if bg_color == C_NAVY else C_NAVY)
        pill_txt = C_GREEN_DARK if is_light else C_WHITE
        pill_w = min(w - 0.56, max(2.45, len(badge) * 0.132 + 0.55))
        pill = add_rounded_card(slide, x + 0.28, top_cursor, pill_w, 0.42, fill_color=pill_bg, border_color=None, radius=0.35)
        ptf = pill.text_frame
        ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pp = ptf.paragraphs[0]
        pp.alignment = PP_ALIGN.CENTER
        pr = pp.add_run()
        pr.text = badge
        pr.font.name = FONT_BOLD
        pr.font.size = Pt(13.5)
        pr.font.color.rgb = pill_txt
        pr.font.bold = True
        top_cursor += 0.48

    add_textbox(
        slide,
        x=x + 0.28,
        y=top_cursor,
        w=w - 0.56,
        h=0.54,
        text=title,
        font_name=FONT_BOLD,
        font_size=title_size,
        color=t_clr,
        bold=True,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide,
        x=x + 0.28,
        y=top_cursor + 0.58,
        w=w - 0.56,
        h=max(0.45, (y + h) - (top_cursor + 0.74)),
        text=body,
        font_name=FONT_BODY,
        font_size=body_size,
        color=b_clr,
        line_spacing=1.18,
    )


def add_screenshot_placeholder(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    slot_badge: str,
    slot_title: str,
    slot_hint: str,
) -> None:
    """Kotak placeholder berbingkai putus-putus rapi siap tempel screenshot asli."""
    add_rounded_card(
        slide,
        x=x,
        y=y,
        w=w,
        h=h,
        fill_color=C_WHITE,
        border_color=C_GREEN,
        border_pt=2.0,
        radius=0.03,
        dash_style=MSO_LINE_DASH_STYLE.DASH,
    )
    # Inner soft dropzone
    add_rounded_card(
        slide,
        x=x + 0.18,
        y=y + 0.18,
        w=w - 0.36,
        h=h - 0.36,
        fill_color=C_MINT,
        border_color=C_BORDER,
        border_pt=1.0,
        radius=0.025,
    )
    pill = add_rounded_card(
        slide,
        x=x + (w - 4.50) / 2.0,
        y=y + h * 0.19,
        w=4.50,
        h=0.46,
        fill_color=C_NAVY,
        border_color=None,
        radius=0.35,
    )
    ptf = pill.text_frame
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pr = pp.add_run()
    pr.text = slot_badge
    pr.font.name = FONT_BOLD
    pr.font.size = Pt(14.0)
    pr.font.color.rgb = C_WHITE
    pr.font.bold = True

    add_textbox(
        slide,
        x=x + 0.40,
        y=y + h * 0.40,
        w=w - 0.80,
        h=0.68,
        text=slot_title,
        font_name=FONT_BOLD,
        font_size=19.0,
        color=C_NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide,
        x=x + 0.45,
        y=y + h * 0.62,
        w=w - 0.90,
        h=0.95,
        text=slot_hint,
        font_name=FONT_BODY,
        font_size=15.0,
        color=C_MUTED,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.TOP,
        line_spacing=1.18,
    )


# =============================================================================
# PEMBANGUN 21 SLIDE PRESENTASI AKHIR SIAKAR
# =============================================================================
def build_slide_01_cover(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = prs.slides.add_slide(layout)
    set_slide_background(slide, C_BG)
    vault.place("cover_illust", slide)
    vault.place("top_dots", slide, x_in=10.55, y_in=0.72, w_in=3.51, h_in=0.85)
    vault.place("bottom_grid", slide)

    add_textbox(
        slide,
        x=1.12,
        y=0.92,
        w=9.25,
        h=0.58,
        text="KELOMPOK 9  |  D4RPL.2C — POLITEKNIK NEGERI INDRAMAYU",
        font_name=FONT_BOLD,
        font_size=19.5,
        color=C_GREEN_DARK,
        bold=True,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide,
        x=1.12,
        y=1.68,
        w=8.60,
        h=1.95,
        text="SIAKAR",
        font_name=FONT_HEADING,
        font_size=94.0,
        color=C_NAVY,
        bold=True,
        anchor=MSO_ANCHOR.MIDDLE,
    )

    # Kartu kapsul hijau judul lengkap + ikon panah lingkaran putih asli
    add_rounded_card(slide, x=1.12, y=3.92, w=8.85, h=1.78, fill_color=C_GREEN, border_color=None, radius=0.05)
    vault.place("white_arrow", slide, x_in=1.40, y_in=4.51, w_in=0.60, h_in=0.60)
    add_textbox(
        slide,
        x=2.20,
        y=4.04,
        w=7.52,
        h=1.54,
        text="Sistem Absensi Karyawan Mobile Android dengan\nPengenalan Wajah On-Device & Geofencing",
        font_name=FONT_BOLD,
        font_size=21.5,
        color=C_WHITE,
        bold=True,
        anchor=MSO_ANCHOR.MIDDLE,
        line_spacing=1.22,
    )

    add_textbox(
        slide,
        x=1.12,
        y=6.04,
        w=6.00,
        h=0.48,
        text="DISUSUN OLEH KELOMPOK 9:",
        font_name=FONT_BOLD,
        font_size=18.5,
        color=C_NAVY,
        bold=True,
    )

    tb_members = add_textbox(slide, x=1.12, y=6.56, w=8.80, h=2.10)
    members = [
        [("Ahmad Yusuf", FONT_BOLD, 21.0, C_BLACK, True, False), ("  (NIM: 2305058)", FONT_BODY, 20.0, C_MUTED, False, False)],
        [("Irwan Afandi", FONT_BOLD, 21.0, C_BLACK, True, False), ("  (NIM: 2305066)", FONT_BODY, 20.0, C_MUTED, False, False)],
        [("Nurmala Rahmawati", FONT_BOLD, 21.0, C_BLACK, True, False), ("  (NIM: 2305077)", FONT_BODY, 20.0, C_MUTED, False, False)],
        [("Tiara Sifani", FONT_BOLD, 21.0, C_BLACK, True, False), ("  (NIM: 2305083)", FONT_BODY, 20.0, C_MUTED, False, False)],
    ]
    add_rich_paragraphs(tb_members.text_frame, members, space_after_pt=4.0, line_spacing=1.15)

    add_textbox(
        slide,
        x=1.12,
        y=8.96,
        w=9.25,
        h=0.52,
        text="Presentasi Akhir Mata Kuliah MPPL  •  Tahun Akademik 2026",
        font_name=FONT_BOLD,
        font_size=17.5,
        color=C_NAVY,
        bold=True,
    )


def build_slide_02_latar_belakang(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = prs.slides.add_slide(layout)
    set_slide_background(slide, C_BG)
    vault.place("bottom_grid", slide)
    vault.place("problem_illust", slide, x_in=0.82, y_in=2.10, w_in=7.45, h_in=6.55)
    add_slide_badge(slide, 2)

    # Banner konteks ringkas di bawah ilustrasi kiri
    add_rounded_card(slide, x=0.95, y=8.72, w=7.25, h=1.02, fill_color=C_NAVY, border_color=None, radius=0.05)
    add_textbox(
        slide,
        x=1.18,
        y=8.80,
        w=6.80,
        h=0.86,
        text="Solusi SIAKAR: AI Wajah On-Device (TFLite) + Liveness L1 + Device Binding + Geofencing Haversine Otoritatif Server",
        font_name=FONT_BOLD,
        font_size=15.5,
        color=C_WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )

    add_textbox(
        slide,
        x=8.70,
        y=0.62,
        w=8.95,
        h=1.05,
        text="Latar Belakang & Masalah",
        font_name=FONT_HEADING,
        font_size=44.0,
        color=C_NAVY,
        bold=True,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    vault.place("green_arrow", slide, x_in=8.70, y_in=1.80, w_in=0.60, h_in=0.60)
    add_textbox(
        slide,
        x=9.48,
        y=1.80,
        w=9.35,
        h=0.60,
        text="Lima Kelemahan Absensi Konvensional & Solusi Aktual SIAKAR",
        font_name=FONT_BOLD,
        font_size=21.0,
        color=C_NAVY,
        bold=True,
        anchor=MSO_ANCHOR.MIDDLE,
    )

    problems = [
        ("1", "Titip Absen & Pemalsuan Identitas", "Verifikasi wajah CNN CosFace 128-d on-device, tantangan Liveness L1 dua langkah, dan pengikatan perangkat (X-Device-Id)."),
        ("2", "Presensi di Luar Lokasi Kerja", "Validasi radius lokasi kantor menggunakan rumus Haversine di server (geofencing) disertai penolakan Mock GPS."),
        ("3", "Rekap Manual Lambat & Rawan Salah", "Penentuan status Hadir/Terlambat otomatis berdasar waktu server WIB, Dasbor 4 KPI, koreksi wajib alasan, & ekspor CSV."),
        ("4", "Pengajuan Izin/Cuti Tidak Terlacak", "Pengajuan izin, sakit, & cuti terpusat dengan transaksi persetujuan atomik oleh Atasan langsung serta rekap tim."),
        ("5", "Kerentanan Privasi Data Biometrik", "Pencocokan berbasis vektor embedding terenkripsi AES-256 (Laravel Crypt) dan penyimpanan foto pada disk('private')."),
    ]
    y_cur = 2.66
    for num, p_title, p_sol in problems:
        add_rounded_card(slide, x=8.70, y=y_cur, w=10.18, h=1.30, fill_color=C_WHITE, border_color=C_BORDER, border_pt=1.25, radius=0.04)
        badge_clr = C_GREEN if int(num) % 2 == 1 else C_NAVY
        circ = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(8.94), Inches(y_cur + 0.30), Inches(0.68), Inches(0.68))
        circ.fill.solid()
        circ.fill.fore_color.rgb = badge_clr
        circ.line.fill.background()
        ctf = circ.text_frame
        ctf.vertical_anchor = MSO_ANCHOR.MIDDLE
        cp = ctf.paragraphs[0]
        cp.alignment = PP_ALIGN.CENTER
        cr = cp.add_run()
        cr.text = num
        cr.font.name = FONT_BOLD
        cr.font.size = Pt(20.0)
        cr.font.color.rgb = C_WHITE
        cr.font.bold = True

        add_textbox(
            slide,
            x=9.82,
            y=y_cur + 0.12,
            w=8.85,
            h=0.42,
            text=p_title,
            font_name=FONT_BOLD,
            font_size=18.5,
            color=C_NAVY,
            bold=True,
        )
        add_textbox(
            slide,
            x=9.82,
            y=y_cur + 0.54,
            w=8.85,
            h=0.68,
            text=p_sol,
            font_name=FONT_BODY,
            font_size=15.5,
            color=C_BLACK,
            line_spacing=1.15,
        )
        y_cur += 1.44


def build_slide_03_business_requirements(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=3,
        title="Business Requirements",
        subtitle="Tujuh Kebutuhan Bisnis Sistem SIAKAR (BR-01 s.d. BR-07)",
    )
    rows = [
        ["BR-01", "Karyawan dapat absen masuk dan pulang dengan verifikasi wajah on-device (TFLite), liveness detection Level 1, pengikatan perangkat (device_id), dan validasi lokasi GPS (geofencing).", "FR-01, FR-03, FR-04,\nML-01..ML-03", "Tinggi"],
        ["BR-02", "Karyawan dapat mendaftarkan dan memperbarui wajah (enrollment); vektor biometrik disimpan sebagai embedding terenkripsi dan foto referensi disimpan pada private storage.", "FR-02, D-65, D-66", "Tinggi"],
        ["BR-03", "Sistem menentukan status Hadir atau Terlambat secara otomatis berdasarkan jadwal shift, toleransi keterlambatan, dan kalender hari libur nasional.", "FR-03, FR-11,\nD-60..D-63", "Tinggi"],
        ["BR-04", "Karyawan dapat mengajukan izin, sakit, atau cuti secara terpusat, dan atasan langsung dapat menyetujui atau menolaknya dengan status yang terlacak secara atomik.", "FR-06, FR-07, D-68", "Tinggi"],
        ["BR-05", "Admin/HRD dapat mengelola data master (karyawan, departemen, jabatan, reset wajah & perangkat, shift, jadwal kerja, lokasi kantor, dan hari libur nasional).", "FR-10, FR-11, D-67", "Tinggi"],
        ["BR-06", "Admin/HRD memperoleh dasbor pemantauan KPI, laporan rekap absensi (ekspor CSV), serta dapat melakukan koreksi catatan absensi dengan keterangan wajib.", "FR-12, FR-13,\nFR-14, D-69", "Sedang"],
        ["BR-07", "Atasan dapat melihat rekapitulasi kehadiran bawahan/tim langsung secara periodik.", "FR-08", "Sedang"],
    ]
    add_styled_table(
        slide,
        x=1.12,
        y=2.66,
        w=17.76,
        h=7.08,
        headers=["Kode", "Pernyataan Kebutuhan Bisnis (Selaras Sistem Aktual)", "Keterlacakan", "Prioritas"],
        rows=rows,
        col_widths=[1.65, 11.45, 2.86, 1.80],
        font_size=15.8,
        header_size=17.5,
        alignments=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        bold_cols=(0, 3),
    )


def build_slide_04_tujuan_dan_lingkup(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=4,
        title="Tujuan Proyek & Ruang Lingkup",
        subtitle="Lima Tujuan Utama Rekayasa serta Batas Tegas In-Scope vs Out-of-Scope",
    )

    goals = [
        (C_GREEN, "1. Verifikasi Kehadiran & Lokasi Akurat", "Presensi tervalidasi lewat CNN wajah on-device, Liveness L1, X-Device-Id, dan geofencing Haversine di server."),
        (C_NAVY, "2. Pencatatan Cepat & Rekap Otomatis", "Otomasi status Hadir/Terlambat waktu server WIB, Dasbor 4 KPI + grafik tren 14 hari offline, koreksi, & ekspor CSV."),
        (C_NAVY, "3. Alur Izin & Persetujuan Terlacak", "Pengajuan izin/sakit/cuti terpusat di mobile serta persetujuan atomik dan rekap tim oleh Atasan langsung."),
        (C_GREEN, "4. Pengamanan Data Biometrik Berlapis", "Vektor embedding 128-d terenkripsi AES-256 (Crypt) sebagai data pencocokan utama; foto disimpan di disk('private')."),
        (C_NAVY, "5. Tata Kelola WBS, AI Murni & QA", "WBS T-101..T-408, pelatihan CNN & detektor dari nol pada DigiFace-1M (paritas D-32), uji otomatis & 8 skenario UAT."),
    ]
    # Kolom kiri: 5 Tujuan Proyek
    y_g = 2.66
    for clr, g_title, g_desc in goals:
        add_rounded_card(slide, x=1.12, y=y_g, w=9.35, h=1.30, fill_color=clr, border_color=None, radius=0.04)
        add_textbox(slide, x=1.38, y=y_g + 0.12, w=8.85, h=0.42, text=g_title, font_name=FONT_BOLD, font_size=18.5, color=C_WHITE, bold=True)
        add_textbox(slide, x=1.38, y=y_g + 0.54, w=8.85, h=0.68, text=g_desc, font_name=FONT_BODY, font_size=15.0, color=RGBColor(0xF1, 0xF5, 0xF9), line_spacing=1.15)
        y_g += 1.43

    # Kolom kanan atas: IN-SCOPE
    add_rounded_card(slide, x=10.78, y=2.66, w=8.10, h=3.48, fill_color=C_WHITE, border_color=C_GREEN, border_pt=1.75, radius=0.03)
    in_hdr = add_rounded_card(slide, x=11.04, y=2.88, w=7.58, h=0.48, fill_color=C_MINT, border_color=None, radius=0.25)
    add_textbox(slide, x=11.18, y=2.88, w=7.30, h=0.48, text="IN-SCOPE (TERIMPLEMENTASI 100%)", font_name=FONT_BOLD, font_size=16.5, color=C_GREEN_DARK, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb_in = add_textbox(slide, x=11.06, y=3.48, w=7.54, h=2.50)
    in_items = [
        [("• Platform: ", FONT_BOLD, 15.5, C_NAVY, True, False), ("Aplikasi Mobile Android (Flutter) & Panel Web Admin (Laravel 11 Blade/Tailwind + MySQL 12 tabel).", FONT_BODY, 15.5, C_BLACK, False, False)],
        [("• AI Dari Nol: ", FONT_BOLD, 15.5, C_NAVY, True, False), ("CNN CosFace 128-d (τ=0,2167) & Detektor Oval 64×64 (τ=0,52) di CPU lokal (DigiFace-1M), Liveness L1 2 langkah.", FONT_BODY, 15.5, C_BLACK, False, False)],
        [("• Keamanan & Pelaporan: ", FONT_BOLD, 15.5, C_NAVY, True, False), ("Sanctum, X-Device-Id, deteksi Mock GPS, Crypt embedding, foto privat, Dasbor KPI, koreksi & ekspor CSV.", FONT_BODY, 15.5, C_BLACK, False, False)],
    ]
    add_rich_paragraphs(tb_in.text_frame, in_items, space_after_pt=6.0, line_spacing=1.16)

    # Kolom kanan bawah: OUT-OF-SCOPE
    add_rounded_card(slide, x=10.78, y=6.34, w=8.10, h=3.35, fill_color=C_WHITE, border_color=RGBColor(0xDC, 0x26, 0x26), border_pt=1.5, radius=0.03)
    add_rounded_card(slide, x=11.04, y=6.54, w=7.58, h=0.48, fill_color=C_RED_BG, border_color=None, radius=0.25)
    add_textbox(slide, x=11.18, y=6.54, w=7.30, h=0.48, text="OUT-OF-SCOPE (BATASAN TEGAS PROYEK)", font_name=FONT_BOLD, font_size=16.5, color=C_RED_TXT, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb_out = add_textbox(slide, x=11.06, y=7.14, w=7.54, h=2.40)
    out_items = [
        [("• Tanpa Bobot Pretrained / Cloud: ", FONT_BOLD, 15.5, C_RED_TXT, True, False), ("Dilarang ML Kit, InsightFace, FaceNet, MobileFaceNet, OpenCV Haar/DNN, atau Google Colab.", FONT_BODY, 15.5, C_BLACK, False, False)],
        [("• Batas Platform & Mode: ", FONT_BOLD, 15.5, C_RED_TXT, True, False), ("Tanpa build iOS, tanpa mode offline, tanpa pengenalan 1:N, dan tanpa liveness kedipan mata L2.", FONT_BODY, 15.5, C_BLACK, False, False)],
        [("• Fitur Di Luar Cakupan: ", FONT_BOLD, 15.5, C_RED_TXT, True, False), ("Tanpa fallback absen manual 3× gagal, tanpa push notification, tanpa ekspor PDF/XLSX, & tanpa modul payroll.", FONT_BODY, 15.5, C_BLACK, False, False)],
    ]
    add_rich_paragraphs(tb_out.text_frame, out_items, space_after_pt=6.0, line_spacing=1.16)


def build_slide_05_aktor_dan_kebutuhan(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=5,
        title="Aktor & Kebutuhan Sistem",
        subtitle="Tiga Peran Pengguna, Subsistem AI, dan Pilar Non-Fungsional",
    )

    actors = [
        (C_GREEN, "Karyawan (Mobile Android)", "FR-01..FR-06", "Login + pengikatan device_id perdana, registrasi wajah 3–5 foto oval, absen masuk & pulang (Liveness L1 + GPS), pantau Beranda/Riwayat, dan pengajuan izin/sakit/cuti."),
        (C_NAVY, "Atasan (Mobile Android)", "Karyawan + FR-07..FR-08", "Memiliki seluruh hak Karyawan ditambah tab khusus Persetujuan Izin bawahan langsung (id_atasan) dalam transaksi DB atomik serta layar Rekap Kehadiran Tim."),
        (C_GREEN, "Admin / HRD (Web Blade)", "FR-10..FR-14", "Dasbor 4 KPI + grafik tren 14 hari offline, CRUD karyawan/departemen/jabatan/shift/jadwal/lokasi/17 hari libur 2026, reset wajah & perangkat, koreksi wajib alasan, & ekspor CSV."),
        (C_NAVY, "Subsistem AI (TFLite)", "ML-01..ML-04 • Python", "Pelatihan lokal dari nol pada DigiFace-1M: siakar_embedding.tflite (128-d CosFace), detector.tflite (64×64 oval), Liveness L1 dua langkah, serta evaluasi vs baseline HOG/LBP."),
    ]
    x_positions = [1.12, 5.64, 10.16, 14.68]
    for x_pos, (clr, a_title, a_code, a_desc) in zip(x_positions, actors):
        add_solid_feature_card(
            slide,
            x=x_pos,
            y=2.66,
            w=4.20,
            h=3.85,
            bg_color=clr,
            title=a_title,
            body=a_desc,
            badge=a_code,
            title_size=19.5,
            body_size=15.2,
        )

    # Panel bawah: 4 Pilar Non-Fungsional & Keamanan
    add_rounded_card(slide, x=1.12, y=6.78, w=17.76, h=2.94, fill_color=C_WHITE, border_color=C_BORDER, border_pt=1.25, radius=0.03)
    add_textbox(slide, x=1.42, y=6.94, w=17.16, h=0.46, text="Spesifikasi Kebutuhan Non-Fungsional & Otoritas Keamanan Aktual", font_name=FONT_BOLD, font_size=20.0, color=C_NAVY, bold=True)

    nfrs = [
        ("Keamanan Berlapis", "Hash bcrypt, token Sanctum, middleware EnsureDeviceBound (X-Device-Id), Crypt AES-256-CBC, disk('private'), & rate limit CACHE_STORE=file."),
        ("Server sebagai Otoritas", "Waktu kehadiran memakai jam server WIB; jarak Haversine, jadwal shift, hari libur, dan skor kosinus ≥ 0,2167 diputuskan di server."),
        ("Paritas Praproses D-32", "Satu spesifikasi preprocess.json (floor crop, bilinear half_pixel, floor_half_up, RGB [-1,1]) identik 100% antara Python dan Dart."),
        ("Keandalan & Audit", "Respons JSON seragam (ApiResponse) dengan kode error deterministik (FACE_MISMATCH, OUT_OF_RADIUS, DEVICE_MISMATCH) & UI Bahasa Indonesia."),
    ]
    nx = 1.40
    for n_title, n_body in nfrs:
        add_rounded_card(slide, x=nx, y=7.50, w=4.12, h=1.98, fill_color=C_MINT, border_color=C_BORDER, border_pt=1.0, radius=0.04)
        add_textbox(slide, x=nx + 0.18, y=7.62, w=3.76, h=0.40, text=n_title, font_name=FONT_BOLD, font_size=16.5, color=C_GREEN_DARK, bold=True)
        add_textbox(slide, x=nx + 0.18, y=8.04, w=3.76, h=1.34, text=n_body, font_name=FONT_BODY, font_size=14.2, color=C_BLACK, line_spacing=1.15)
        nx += 4.34


def build_slide_06_manajemen_proyek(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=6,
        title="Manajemen Proyek: WBS & Risiko",
        subtitle="Jadwal 4 Fase (T-101..T-408) dengan Jalur Kritis ML & Realisasi Mitigasi",
        compact_header=True,
    )

    # Kiri: Gantt Chart
    add_contained_picture(
        slide,
        DIAG_DIR / "01_gantt_chart.png",
        box_x=1.12,
        box_y=1.70,
        box_w=9.85,
        box_h=8.04,
        pad=0.14,
        caption="Gambar 1 — Gantt Chart WBS SIAKAR Fase 1–4 (T-101 s.d. T-408)",
    )

    # Kanan atas: Ringkasan 4 Fase WBS
    add_rounded_card(slide, x=11.22, y=1.70, w=7.66, h=3.62, fill_color=C_NAVY, border_color=None, radius=0.03)
    add_textbox(slide, x=11.48, y=1.86, w=7.14, h=0.44, text="4 Fase Eksekusi Monorepo (28 Hari, 4 Jalur Paralel)", font_name=FONT_BOLD, font_size=19.0, color=C_WHITE, bold=True)
    tb_wbs = add_textbox(slide, x=11.48, y=2.38, w=7.14, h=2.82)
    wbs_items = [
        [("• Mgg 1 (Fondasi & Data): ", FONT_BOLD, 15.0, RGBColor(0x86, 0xEF, 0xAC), True, False), ("T-101..T-132 — Monorepo, DigiFace-1M, D-32, split A/B/C, HOG/LBP, 12 tabel & Auth API.", FONT_BODY, 14.8, C_WHITE, False, False)],
        [("• Mgg 2 (Model AI & Inti): ", FONT_BOLD, 15.0, RGBColor(0x86, 0xEF, 0xAC), True, False), ("T-201..T-233 — Latih CNN CosFace 30 epoch & detektor, ekspor TFLite, enroll & check-in.", FONT_BODY, 14.8, C_WHITE, False, False)],
        [("• Mgg 3 (Integrasi Penuh): ", FONT_BOLD, 15.0, RGBColor(0x86, 0xEF, 0xAC), True, False), ("T-301..T-333 — Liveness L1 2 langkah, alur izin & persetujuan Atasan, Dasbor KPI & CSV.", FONT_BODY, 14.8, C_WHITE, False, False)],
        [("• Mgg 4 (Stabilisasi & QA): ", FONT_BOLD, 15.0, RGBColor(0x86, 0xEF, 0xAC), True, False), ("T-401..T-408 — Feature freeze, DemoDataSeeder, 116 tes otomatis, 8 UAT & Laporan Akhir.", FONT_BODY, 14.8, C_WHITE, False, False)],
    ]
    add_rich_paragraphs(tb_wbs.text_frame, wbs_items, space_after_pt=5.0, line_spacing=1.15)

    # Kanan bawah: Tabel Mitigasi Risiko Utama R-01..R-07
    risk_rows = [
        ["R-01", "Latih CPU 8GB RAM", "Benchmark 1 epoch (280,45 img/s, Peak RAM 551 MB via tf.data) & checkpoint."],
        ["R-02", "Domain Gap Sintetis", "Augmentasi intensif, analisis jujur di laporan, & protokol cahaya demo."],
        ["R-04", "Selisih Python↔Dart", "Kontrak tunggal D-32 + unit test golden vectors (paritas 100%)."],
        ["R-06", "Konversi TFLite", "Operator standar Keras → paritas kosinus Keras ↔ TFLite = 1,0000."],
        ["R-07", "Rate Limit HTTP 500", "Perbaikan permanen CACHE_STORE=file pada config/cache.php & .env.example."],
    ]
    add_styled_table(
        slide,
        x=11.22,
        y=5.50,
        w=7.66,
        h=4.24,
        headers=["ID", "Risiko Kunci", "Realisasi Mitigasi Aktual"],
        rows=risk_rows,
        col_widths=[0.96, 2.05, 4.65],
        font_size=13.8,
        header_size=15.0,
        alignments=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.LEFT],
        bold_cols=(0, 1),
    )


def build_slide_07_arsitektur_sistem(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=7,
        title="Arsitektur Sistem Terintegrasi",
        subtitle="Integrasi Mobile TFLite On-Device, REST API Laravel 11, & Pipeline ML",
        compact_header=True,
    )

    add_contained_picture(
        slide,
        DIAG_DIR / "02_arsitektur_sistem.png",
        box_x=1.12,
        box_y=1.70,
        box_w=10.55,
        box_h=8.04,
        pad=0.14,
        caption="Gambar 2 — Arsitektur Sistem Terintegrasi & Aliran Artefak Model SIAKAR",
    )

    stacks = [
        (C_GREEN, "Mobile Android (mobile/)", "Flutter + Clean Architecture", "State management Cubit, DI get_it, go_router, Dio interceptor (Bearer + X-Device-Id), geolocator (isMocked), serta inferensi lokal tflite_flutter (detector.tflite & siakar_embedding.tflite)."),
        (C_NAVY, "Backend & Web Admin (admin/)", "Laravel 11 + Blade + MySQL", "REST API /api/v1 berautentikasi Sanctum, zona waktu Asia/Jakarta, Haversine & Cosine Similarity di server, enkripsi Crypt, Storage::disk('private'), & Web Admin Blade/Tailwind offline."),
        (C_GREEN, "Pipeline AI Lokal (ml/)", "Python + TensorFlow / Keras", "Pelatihan CPU lokal dari nol pada 1.000 identitas (72.000 citra) DigiFace-1M, split disjoint A/B/C (seed=42), kontrak preprocess.json D-32, serta verifikasi paritas SHA-256."),
    ]
    sy = 1.70
    for clr, s_title, s_badge, s_body in stacks:
        add_solid_feature_card(
            slide,
            x=11.92,
            y=sy,
            w=6.96,
            h=2.54,
            bg_color=clr,
            title=s_title,
            body=s_body,
            badge=s_badge,
            title_size=19.0,
            body_size=14.6,
        )
        sy += 2.75


def build_slide_08_usecase_dan_activity(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=8,
        title="Pemodelan Use Case & Activity",
        subtitle="Interaksi Tiga Aktor serta Alur Kerja Lintas Swimlane",
        compact_header=True,
    )

    add_contained_picture(
        slide,
        DIAG_DIR / "06_use_case.png",
        box_x=1.12,
        box_y=1.70,
        box_w=9.15,
        box_h=6.88,
        pad=0.12,
        caption="Gambar 6 — Use Case Diagram (Pewarisan Atasan → Karyawan & <<include>>)",
    )
    add_contained_picture(
        slide,
        DIAG_DIR / "07_activity_diagram.png",
        box_x=10.50,
        box_y=1.70,
        box_w=8.38,
        box_h=6.88,
        pad=0.12,
        caption="Gambar 7 — Activity Diagram Swimlane (Registrasi, Absensi, & Izin)",
    )

    add_rounded_card(slide, x=1.12, y=8.76, w=17.76, h=0.98, fill_color=C_WHITE, border_color=C_BORDER, border_pt=1.25, radius=0.04)
    tb = add_textbox(slide, x=1.38, y=8.86, w=17.24, h=0.78, anchor=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(
        tb.text_frame,
        [[
            ("Sorotan Pemodelan: ", FONT_BOLD, 16.0, C_GREEN_DARK, True, False),
            ("Aktor ", FONT_BODY, 15.8, C_BLACK, False, False),
            ("Atasan", FONT_BOLD, 15.8, C_NAVY, True, False),
            (" mewarisi seluruh use case ", FONT_BODY, 15.8, C_BLACK, False, False),
            ("Karyawan", FONT_BOLD, 15.8, C_NAVY, True, False),
            (" ditambah Persetujuan Izin & Rekap Tim; use case Absen Masuk/Pulang mewajibkan ", FONT_BODY, 15.8, C_BLACK, False, False),
            ("<<include>> Verifikasi Biometrik Wajah & Validasi Geofencing GPS", FONT_BOLD, 15.8, C_NAVY, True, False),
            (".", FONT_BODY, 15.8, C_BLACK, False, False),
        ]],
    )


def build_slide_09_dfd_0_dan_1(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=9,
        title="Pemodelan Aliran Data: DFD 0 & 1",
        subtitle="Diagram Konteks serta Dekomposisi 6 Proses Utama & 6 Data Store",
        compact_header=True,
    )

    # Kiri atas: DFD Level 0
    add_contained_picture(
        slide,
        DIAG_DIR / "03_dfd_level_0.png",
        box_x=1.12,
        box_y=1.70,
        box_w=7.55,
        box_h=3.88,
        pad=0.12,
        caption="Gambar 3 — DFD Level 0 (Diagram Konteks SIAKAR)",
    )

    # Kiri bawah: Ringkasan 6 Proses & 6 Data Store (sinkron laporan)
    add_rounded_card(slide, x=1.12, y=5.76, w=7.55, h=3.98, fill_color=C_NAVY, border_color=None, radius=0.03)
    add_textbox(slide, x=1.36, y=5.90, w=7.06, h=0.42, text="Keseimbangan Arus Data (6 Proses & D1–D6)", font_name=FONT_BOLD, font_size=18.5, color=C_WHITE, bold=True)
    tb_dfd = add_textbox(slide, x=1.36, y=6.38, w=7.06, h=3.22)
    dfd_items = [
        [("• 1.0 Autentikasi & Device Binding ", FONT_BOLD, 14.5, RGBColor(0x86, 0xEF, 0xAC), True, False), ("↔ D1 Pengguna & Karyawan", FONT_BODY, 14.5, C_WHITE, False, False)],
        [("• 2.0 Registrasi Wajah ", FONT_BOLD, 14.5, RGBColor(0x86, 0xEF, 0xAC), True, False), ("→ D2 Data Wajah (embedding Crypt & foto privat)", FONT_BODY, 14.5, C_WHITE, False, False)],
        [("• 3.0 Absensi Masuk & Pulang ", FONT_BOLD, 14.5, RGBColor(0x86, 0xEF, 0xAC), True, False), ("↔ D2, D3 Jadwal/Shift, D4 Lokasi/Libur → D5 Absensi", FONT_BODY, 14.5, C_WHITE, False, False)],
        [("• 4.0 Pengajuan & Persetujuan Izin ", FONT_BOLD, 14.5, RGBColor(0x86, 0xEF, 0xAC), True, False), ("↔ D6 Pengajuan Izin & D5 Absensi", FONT_BODY, 14.5, C_WHITE, False, False)],
        [("• 5.0 Manajemen Master Data & Jadwal ", FONT_BOLD, 14.5, RGBColor(0x86, 0xEF, 0xAC), True, False), ("→ D1, D2 (reset), D3, D4", FONT_BODY, 14.5, C_WHITE, False, False)],
        [("• 6.0 Monitoring, Koreksi & Laporan CSV ", FONT_BOLD, 14.5, RGBColor(0x86, 0xEF, 0xAC), True, False), ("← D1..D6 (Dasbor KPI & CSV)", FONT_BODY, 14.5, C_WHITE, False, False)],
    ]
    add_rich_paragraphs(tb_dfd.text_frame, dfd_items, space_after_pt=4.0, line_spacing=1.15)

    # Kanan: DFD Level 1 penuh
    add_contained_picture(
        slide,
        DIAG_DIR / "04_dfd_level_1.png",
        box_x=8.92,
        box_y=1.70,
        box_w=9.96,
        box_h=8.04,
        pad=0.14,
        caption="Gambar 4 — DFD Level 1 Sistem SIAKAR (Proses 1.0–6.0 & Data Store D1–D6)",
    )


def build_slide_10_dfd_level_2(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=10,
        title="DFD Level 2: Proses 3.0 Absensi",
        subtitle="Dekomposisi Lima Subproses Verifikasi Presensi Masuk & Pulang",
        compact_header=True,
    )

    add_contained_picture(
        slide,
        DIAG_DIR / "05_dfd_level_2_absensi.png",
        box_x=1.12,
        box_y=1.70,
        box_w=11.35,
        box_h=8.04,
        pad=0.14,
        caption="Gambar 5 — DFD Level 2 Dekomposisi Proses 3.0 (Subproses 3.1 s.d. 3.5)",
    )

    subprocs = [
        ("3.1", "Validasi Jadwal & Hari Libur", "Memeriksa jadwal_karyawan aktif & memastikan tanggal tidak terdaftar di D4 Hari Libur."),
        ("3.2", "Deteksi Wajah & Liveness L1", "Menjalankan detector.tflite (≥ 0,52) dan memvalidasi tantangan gerak 2 langkah di perangkat."),
        ("3.3", "Ekstraksi & Pencocokan Embedding", "Mengekstrak vektor 128-d on-device lalu mencocokkan Cosine Similarity (≥ 0,2167) terhadap D2."),
        ("3.4", "Validasi Mock GPS & Geofencing", "Menolak koordinat isMocked dan menghitung jarak Haversine ke lokasi kantor terdekat di D4."),
        ("3.5", "Pencatatan Absensi & Foto Privat", "Menetapkan status hadir/terlambat berdasar jam server WIB, menyimpan ke D5 & foto privat."),
    ]
    sy = 1.70
    for idx, (code, sp_title, sp_desc) in enumerate(subprocs):
        clr = C_GREEN if idx % 2 == 0 else C_NAVY
        add_rounded_card(slide, x=12.70, y=sy, w=6.18, h=1.48, fill_color=clr, border_color=None, radius=0.04)
        add_textbox(slide, x=12.92, y=sy + 0.10, w=5.74, h=0.40, text=f"{code}  {sp_title}", font_name=FONT_BOLD, font_size=17.0, color=C_WHITE, bold=True)
        add_textbox(slide, x=12.92, y=sy + 0.50, w=5.74, h=0.88, text=sp_desc, font_name=FONT_BODY, font_size=14.2, color=RGBColor(0xF1, 0xF5, 0xF9), line_spacing=1.14)
        sy += 1.64


def build_slide_11_flowchart_ai(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=11,
        title="Flowchart Verifikasi AI & Geofencing",
        subtitle="Alur Algoritma Praproses D-32, Detektor, Liveness L1, Haversine, & Cosine",
        compact_header=True,
    )

    add_contained_picture(
        slide,
        DIAG_DIR / "08_flowchart_verifikasi_ai.png",
        box_x=1.12,
        box_y=1.70,
        box_w=8.60,
        box_h=8.04,
        pad=0.14,
        caption="Gambar 8 — Flowchart Verifikasi Biometrik Wajah, Liveness L1, & Geofencing",
    )

    stages = [
        (C_NAVY, "Tahap 1 — Kontrak Praproses Tunggal D-32", "Potong area oval wajah dengan pembulatan floor, ubah ukuran bilinear (half_pixel, clamp_to_edge, anti_aliasing=false), bulatkan floor_half_up, lalu normalisasi RGB ke [-1, 1]."),
        (C_GREEN, "Tahap 2 — Detektor Oval & Liveness L1 (On-Device)", "Model detector.tflite (64×64) memastikan skor wajah ≥ 0,52 di Langkah 1/2 (netral) dan memverifikasi perubahan posisi/skala kotak pembatas [cx, cy, w, h] di Langkah 2/2."),
        (C_NAVY, "Tahap 3 — Embedding 128-d & Cek Mock GPS", "Model siakar_embedding.tflite (112×112) menghasilkan vektor 128-d ternormalisasi L2; klien memeriksa flag isMocked GPS lalu mengirim embedding + koordinat + foto bukti."),
        (C_GREEN, "Tahap 4 — Keputusan Otoritatif Server Laravel", "Server memvalidasi X-Device-Id, jadwal & libur, jarak Haversine ≤ radius_meter, serta Cosine Similarity ≥ 0,2167 terhadap embedding terdekripsi sebelum mencatat kehadiran."),
    ]
    sy = 1.70
    for clr, st_title, st_body in stages:
        add_solid_feature_card(
            slide,
            x=9.98,
            y=sy,
            w=8.90,
            h=1.88,
            bg_color=clr,
            title=st_title,
            body=st_body,
            title_size=18.0,
            body_size=14.6,
        )
        sy += 2.05


def build_slide_12_sequence_diagrams(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=12,
        title="Sequence Diagram Autentikasi & Transaksi",
        subtitle="Pengikatan Perangkat (X-Device-Id), Check-In Presensi, dan Persetujuan Izin",
        compact_header=True,
    )

    add_contained_picture(
        slide,
        DIAG_DIR / "09_sequence_auth.png",
        box_x=1.12,
        box_y=1.70,
        box_w=8.70,
        box_h=6.88,
        pad=0.12,
        caption="Gambar 9 — Sequence Autentikasi Sanctum & Pengikatan X-Device-Id",
    )
    add_contained_picture(
        slide,
        DIAG_DIR / "10_sequence_absensi_izin.png",
        box_x=10.18,
        box_y=1.70,
        box_w=8.70,
        box_h=6.88,
        pad=0.12,
        caption="Gambar 10 — Sequence Check-In Absensi & Transaksi Persetujuan Izin Atasan",
    )

    add_rounded_card(slide, x=1.12, y=8.76, w=17.76, h=0.98, fill_color=C_WHITE, border_color=C_BORDER, border_pt=1.25, radius=0.04)
    tb = add_textbox(slide, x=1.38, y=8.86, w=17.24, h=0.78, anchor=MSO_ANCHOR.MIDDLE)
    add_rich_paragraphs(
        tb.text_frame,
        [[
            ("Jaminan Integritas: ", FONT_BOLD, 16.0, C_GREEN_DARK, True, False),
            ("Login perdana mengikat ", FONT_BODY, 15.6, C_BLACK, False, False),
            ("pengguna.device_id", FONT_BOLD, 15.6, C_NAVY, True, False),
            (" (perangkat berbeda ditolak HTTP 403 ", FONT_BODY, 15.6, C_BLACK, False, False),
            ("DEVICE_MISMATCH", FONT_BOLD, 15.6, C_NAVY, True, False),
            ("); persetujuan izin Atasan dibungkus ", FONT_BODY, 15.6, C_BLACK, False, False),
            ("DB::transaction", FONT_BOLD, 15.6, C_NAVY, True, False),
            (" yang otomatis menyinkronkan baris ", FONT_BODY, 15.6, C_BLACK, False, False),
            ("absensi", FONT_BOLD, 15.6, C_NAVY, True, False),
            (" pada seluruh tanggal rentang izin.", FONT_BODY, 15.6, C_BLACK, False, False),
        ]],
    )


def build_slide_13_erd_12_tabel(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=13,
        title="Perancangan Basis Data: ERD 12 Tabel",
        subtitle="Skema Relasional MySQL Aktual SIAKAR Beserta Kunci Primer & Asing",
        compact_header=True,
    )

    add_contained_picture(
        slide,
        DIAG_DIR / "11_erd_siakar.png",
        box_x=1.12,
        box_y=1.70,
        box_w=10.95,
        box_h=8.04,
        pad=0.14,
        caption="Gambar 11 — Entity Relationship Diagram (ERD) 12 Tabel Basis Data SIAKAR",
    )

    add_rounded_card(slide, x=12.30, y=1.70, w=6.58, h=8.04, fill_color=C_WHITE, border_color=C_BORDER, border_pt=1.25, radius=0.03)
    add_textbox(slide, x=12.56, y=1.88, w=6.06, h=0.46, text="Kamus Ringkas 12 Tabel MySQL", font_name=FONT_BOLD, font_size=20.0, color=C_NAVY, bold=True)

    groups = [
        (C_NAVY, "Organisasi & Autentikasi (5 Tabel)", "• departemen & jabatan — Master unit kerja\n• karyawan — Data induk + self-FK id_atasan\n• pengguna — Akun login, role, & device_id\n• personal_access_tokens — Token API Sanctum"),
        (C_GREEN, "Biometrik Wajah (1 Tabel)", "• data_wajah — Vektor embedding 128-d terenkripsi Crypt (1:1 per karyawan) & path foto privat"),
        (C_NAVY, "Jadwal, Lokasi & Libur (4 Tabel)", "• shift — Jam masuk/pulang & toleransi_menit\n• jadwal_karyawan — Penugasan shift harian\n• lokasi_kantor — Koordinat GPS & radius_meter\n• hari_libur — 17 Hari Libur Nasional 2026"),
        (C_GREEN, "Transaksi Operasional (2 Tabel)", "• absensi — Unik (id_karyawan, tanggal), skor wajah, jarak GPS, bukti privat, & keterangan koreksi\n• pengajuan_izin — Izin/sakit/cuti & id_penyetuju"),
    ]
    gy = 2.44
    for idx, (clr, g_title, g_body) in enumerate(groups):
        gh = 1.78 if idx in (0, 2, 3) else 1.20
        add_rounded_card(slide, x=12.52, y=gy, w=6.14, h=gh, fill_color=C_MINT, border_color=C_BORDER, border_pt=1.0, radius=0.03)
        add_textbox(slide, x=12.70, y=gy + 0.08, w=5.78, h=0.34, text=g_title, font_name=FONT_BOLD, font_size=15.5, color=clr, bold=True)
        add_textbox(slide, x=12.70, y=gy + 0.42, w=5.78, h=gh - 0.46, text=g_body, font_name=FONT_BODY, font_size=13.8, color=C_BLACK, line_spacing=1.14)
        gy += gh + 0.14


def build_slide_14_class_diagram(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=14,
        title="Class Diagram Backend & Mobile",
        subtitle="Service Layer Laravel 11 serta Clean Architecture + Cubit pada Flutter",
        compact_header=True,
    )

    add_contained_picture(
        slide,
        DIAG_DIR / "12_class_diagram.png",
        box_x=1.12,
        box_y=1.70,
        box_w=11.35,
        box_h=8.04,
        pad=0.14,
        caption="Gambar 12 — Class Diagram Arsitektur Backend Eloquent/Service & Mobile Clean Architecture",
    )

    cards = [
        (C_NAVY, "Backend Service Layer (admin/)", "Controller tipis mendelegasikan validasi ke FormRequest dan logika bisnis ke AuthService, FaceEnrollmentService, FaceMatchService, GeofenceService, AttendanceService, & LeaveService dengan respons seragam ApiResponse."),
        (C_GREEN, "Mobile Clean Architecture (mobile/)", "Pemisahan tegas Presentation (Cubit + State) → Domain (Entity, UseCase, Repository Interface murni tanpa Dio/Flutter) ← Data (RepositoryImpl, RemoteDataSource, Model JSON)."),
        (C_NAVY, "On-Device ML Services (tflite_flutter)", "ImagePreprocessor (kontrak D-32), DetectorService (detector.tflite 64×64), LivenessService (evaluasi tantangan gerak 2 langkah), & EmbeddingService (siakar_embedding.tflite 128-d)."),
    ]
    cy = 1.70
    for clr, c_title, c_body in cards:
        add_solid_feature_card(
            slide,
            x=12.70,
            y=cy,
            w=6.18,
            h=2.54,
            bg_color=clr,
            title=c_title,
            body=c_body,
            title_size=18.5,
            body_size=14.6,
        )
        cy += 2.75


def build_slide_15_web_admin(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=15,
        title="Implementasi Panel Web Admin",
        subtitle="Dasbor Operasional HR Offline, Master Data, Koreksi Absensi, & Ekspor CSV",
    )

    # Kolom kiri: Fitur aktual Web Admin Blade
    features = [
        (C_NAVY, "Dasbor Operasional 4 KPI & Grafik Offline", "Menampilkan kartu KPI interaktif (Karyawan & Wajah Terdaftar, Kehadiran Hari/Bulan Ini, Izin Pending, Perlu Koreksi) serta grafik batang bertumpuk tren 14 hari kerja 100% offline berbasis Tailwind/SVG murni."),
        (C_GREEN, "Kelola Master, Reset Biometrik & Libur 2026", "CRUD Departemen, Jabatan, Karyawan (termasuk aksi Reset Wajah & Reset Perangkat), Shift, Jadwal Kerja, Lokasi Kantor (geofence), serta 17 Hari Libur Nasional 2026 (DemoDataSeeder)."),
        (C_NAVY, "Koreksi Wajib Keterangan & Ekspor CSV", "Panel pintas catatan lupa check-out, form Koreksi Absensi dengan kolom keterangan wajib untuk jejak audit, serta filter Laporan Rekap bulanan yang dapat diunduh langsung ke format CSV."),
    ]
    fy = 2.66
    for clr, f_title, f_body in features:
        add_solid_feature_card(
            slide,
            x=1.12,
            y=fy,
            w=7.55,
            h=2.22,
            bg_color=clr,
            title=f_title,
            body=f_body,
            title_size=18.5,
            body_size=14.6,
        )
        fy += 2.41

    # Kolom kanan: 2 Kotak Placeholder Screenshot Web Admin
    add_screenshot_placeholder(
        slide,
        x=8.98,
        y=2.66,
        w=9.90,
        h=3.40,
        slot_badge="PLACEHOLDER SCREENSHOT WEB 1",
        slot_title="Dasbor Panel Admin SIAKAR (/admin)",
        slot_hint="Tempelkan tangkapan layar Dasbor Web Admin yang menampilkan 4 Kartu KPI,\nGrafik Tren Kehadiran 14 Hari Kerja Offline, serta panel Perlu Koreksi Cepat & Hari Libur 2026.",
    )
    add_screenshot_placeholder(
        slide,
        x=8.98,
        y=6.30,
        w=9.90,
        h=3.40,
        slot_badge="PLACEHOLDER SCREENSHOT WEB 2",
        slot_title="Koreksi Absensi & Laporan Rekapitulasi CSV (/admin/laporan)",
        slot_hint="Tempelkan tangkapan layar tabel Laporan Rekapitulasi Kehadiran (Hadir, Terlambat,\nIzin/Sakit/Cuti, Alpa) beserta tombol Ekspor CSV atau halaman Koreksi Absensi.",
    )


def build_slide_16_mobile_android(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=16,
        title="Implementasi Aplikasi Mobile Android",
        subtitle="Registrasi Wajah Oval, Liveness L1 Dua Langkah, Izin, & Persetujuan Atasan",
    )

    features = [
        (C_GREEN, "Registrasi Wajah Mandiri (3–5 Foto Oval)", "Layar penjelasan izin kamera kontekstual, pratinjau kamera depan berbingkai panduan oval (0,70 × 0,85), penolakan otomatis bingkai non-wajah (FACE_NOT_IN_OVAL), dan ekstraksi embedding on-device."),
        (C_NAVY, "Presensi Masuk/Pulang & Liveness L1 (1/2–2/2)", "Menampilkan kartu estimasi jarak GPS ke kantor, validasi wajah netral Langkah 1/2, tantangan gerak acak Langkah 2/2 (geser/angguk/skala), cek Mock GPS, serta hasil status waktu server WIB."),
        (C_GREEN, "Layanan Mandiri Karyawan & Modul Atasan", "Sinkronisasi Beranda & Riwayat bulanan, pengajuan izin/sakit/cuti (+ unggah bukti), serta kemunculan otomatis tab Persetujuan Izin & Rekap Kehadiran Tim khusus pada akun peran Atasan."),
    ]
    fy = 2.66
    for clr, f_title, f_body in features:
        add_solid_feature_card(
            slide,
            x=1.12,
            y=fy,
            w=7.55,
            h=2.22,
            bg_color=clr,
            title=f_title,
            body=f_body,
            title_size=18.5,
            body_size=14.6,
        )
        fy += 2.41

    # Kolom kanan: 2 Kotak Placeholder Screenshot Mobile Samsung SM-A256E
    add_screenshot_placeholder(
        slide,
        x=8.98,
        y=2.66,
        w=9.90,
        h=3.40,
        slot_badge="PLACEHOLDER SCREENSHOT MOBILE 1",
        slot_title="Kamera Panduan Oval & Tantangan Liveness L1 (Samsung SM-A256E)",
        slot_hint="Tempelkan kolase tangkapan layar ponsel Android saat Registrasi Wajah 3–5 Foto,\nLangkah Liveness 1/2–2/2 dengan kartu jarak GPS, serta layar Bukti Absen Masuk Berhasil (HADIR).",
    )
    add_screenshot_placeholder(
        slide,
        x=8.98,
        y=6.30,
        w=9.90,
        h=3.40,
        slot_badge="PLACEHOLDER SCREENSHOT MOBILE 2",
        slot_title="Beranda, Pengajuan Izin Karyawan, & Persetujuan/Rekap Atasan",
        slot_hint="Tempelkan kolase tangkapan layar Beranda/Riwayat Karyawan, form Pengajuan Izin,\nserta tab Persetujuan Izin dan Rekap Tim Bawahan pada akun Atasan.",
    )


def build_slide_17_eksperimen_ai(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=17,
        title="Eksperimen AI: Baseline vs CNN CosFace",
        subtitle="Pelatihan Dari Nol pada 1.000 Identitas (72.000 Citra) DigiFace-1M",
        compact_header=True,
    )

    rows = [
        ["Baseline HOG", "11,02%", "24,98%", "0,7170", "0,4200", "0,4220", "0,4210", "0,6240", "10,30%", "57,90%"],
        ["Baseline LBP", "1,56%", "5,74%", "0,9292", "0,4670", "0,4760", "0,4710", "0,5536", "4,20%", "52,85%"],
        ["Baseline HOG + LBP", "11,52%", "24,81%", "0,8178", "0,4430", "0,4320", "0,4350", "0,6031", "10,00%", "56,25%"],
        ["CNN main_cnn (CosFace 128-d)", "80,94%", "90,15%", "0,2167", "0,1060", "0,1080", "0,1080", "0,9588", "61,60%", "89,30%"],
    ]
    add_styled_table(
        slide,
        x=1.12,
        y=1.64,
        w=17.76,
        h=3.18,
        headers=["Metode / Model", "Top-1 (A)", "Top-5 (A)", "Ambang (B)", "FAR (C)", "FRR (C)", "EER (C)", "ROC AUC", "TAR@1%", "Verif Acc"],
        rows=rows,
        col_widths=[3.86, 1.48, 1.48, 1.62, 1.48, 1.48, 1.54, 1.60, 1.56, 1.66],
        font_size=15.0,
        header_size=15.5,
        alignments=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 9,
        bold_cols=(0, 6, 7),
        highlight_last_row=True,
    )

    add_contained_picture(
        slide,
        ML_REPORTS_DIR / "training_curves_main_cnn.png",
        box_x=1.12,
        box_y=5.02,
        box_w=8.72,
        box_h=4.72,
        pad=0.10,
        caption="Gambar 26 — Kurva Loss & Akurasi 30 Epoch CNN CosFace (Val Terbaik Ep 29: 81,25%)",
    )
    add_contained_picture(
        slide,
        ML_REPORTS_DIR / "cnn_roc_eer_main_cnn.png",
        box_x=10.16,
        box_y=5.02,
        box_w=8.72,
        box_h=4.72,
        pad=0.10,
        caption="Gambar 28 — Kurva ROC (AUC = 0,9588) & Titik EER (10,80% @ τ = 0,2167) Kelompok C",
    )


def build_slide_18_detektor_dan_paritas(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=18,
        title="Evaluasi Detektor Wajah & Paritas TFLite",
        subtitle="Kurva Baseline, Kinerja detector.tflite, & Paritas D-32",
        compact_header=True,
    )

    # Kiri atas: Kurva ROC/EER Baseline Klasik
    add_contained_picture(
        slide,
        ML_REPORTS_DIR / "baseline_roc_eer.png",
        box_x=1.12,
        box_y=1.70,
        box_w=8.92,
        box_h=4.50,
        pad=0.10,
        caption="Gambar 27 — Kurva ROC & FAR/FRR Metode Baseline Klasik HOG, LBP, & HOG+LBP",
    )

    # Kiri bawah: Kartu Verifikasi Paritas Lintas Bahasa D-32 & SHA-256
    add_solid_feature_card(
        slide,
        x=1.12,
        y=6.38,
        w=8.92,
        h=3.38,
        bg_color=C_NAVY,
        badge="PARITAS D-32 & SHA-256",
        title="Konsistensi Numerik Keras ↔ TFLite ↔ Dart Mobile",
        body=(
            "• siakar_embedding.tflite (4,57 MB, 1.198.560 param): Cosine parity Keras vs TFLite = 1,0000.\n"
            "• detector.tflite (1,13 MB, input 64×64): Selisih maks Keras vs TFLite = 1,19 × 10⁻⁷.\n"
            "• Golden Vectors (pytest & flutter test): 5 sampel 112×112 & 4 sampel 64×64 identik 100%; "
            "threshold 0,2167 & 0,52 tersinkronisasi SHA-256 antara ml/, mobile/, dan admin/."
        ),
        title_size=18.5,
        body_size=14.3,
    )

    # Kanan atas: Tabel Evaluasi Detektor Wajah
    det_rows = [
        ["Validasi (1.200)", "0,52", "99,58%", "99,34%", "99,83%", "0,9958", "0,9990", "0,8078"],
        ["Uji / Test (1.200)", "0,52", "99,50%", "99,50%", "99,50%", "0,9950", "0,9999", "0,8021"],
    ]
    add_styled_table(
        slide,
        x=10.26,
        y=1.70,
        w=8.62,
        h=2.48,
        headers=["Himpunan", "τ", "Akurasi", "Presisi", "Recall", "F1", "AUC", "IoU"],
        rows=det_rows,
        col_widths=[1.96, 0.72, 1.06, 1.06, 1.02, 0.94, 0.94, 0.92],
        font_size=13.8,
        header_size=14.2,
        alignments=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 7,
        bold_cols=(0, 5, 6),
        highlight_last_row=True,
        cell_pad_x=0.05,
    )

    # Kanan bawah: Penjelasan Arsitektur Detektor & Liveness L1
    add_solid_feature_card(
        slide,
        x=10.26,
        y=4.42,
        w=8.62,
        h=5.32,
        bg_color=C_WHITE,
        badge="DETEKTOR OVAL & LIVENESS L1",
        title="Peran Ganda detector.tflite di Perangkat",
        body=(
            "1. Pelatihan Murni Sintetis Dari Nol:\n"
            "   Dilatih pada 4.000 potongan wajah DigiFace-1M dan 4.000 citra latar non-wajah prosedural sintetis (tanpa foto manusia nyata).\n\n"
            "2. Penyaring Area Oval (Skor ≥ 0,52):\n"
            "   Menolak tangkapan dinding/meja/wajah melenceng langsung di klien (FACE_NOT_IN_OVAL) sebelum ekstraksi embedding.\n\n"
            "3. Penggerak Liveness L1 Dua Langkah:\n"
            "   Memanfaatkan regresi kotak pembatas [cx, cy, w, h] (Mean IoU 0,8021, MAE 0,0384) untuk memvalidasi perpindahan posisi atau perubahan skala wajah antar-langkah tantangan."
        ),
        title_size=19.5,
        body_size=15.0,
    )


def build_slide_19_pengujian_dan_uat(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=19,
        title="Pengujian Otomatis & Hasil UAT",
        subtitle="Verifikasi Berlapis Lintas Monorepo serta 8 Skenario Demo pada Samsung SM-A256E",
    )

    # Baris Atas: 4 Kartu Metrik Test Suite
    kpis = [
        (C_NAVY, "50 Tests Passed", "php artisan test (admin/)", "847 assertions (0 failed): Auth, Device Binding, Geofence, Cosine, Absensi, Izin, Dasbor, & DemoDataSeeder."),
        (C_GREEN, "0 Issues Found", "flutter analyze (mobile/)", "Analisis statis ketat Dart, null-safety, dan kepatuhan batas lapisan Clean Architecture bersih 100%."),
        (C_NAVY, "44 Tests Passed", "flutter test (mobile/)", "0 failed (2 native DLL skipped di host Windows): Cubit, paritas golden D-32 112×112 & 64×64, Liveness L1."),
        (C_GREEN, "22 Tests Passed", "pytest -v (ml/)", "0 failed: 9 uji kontrak D-32, split disjoint A/B/C, metrik ROC/EER, detektor, & paritas ekspor TFLite."),
    ]
    kx = 1.12
    for clr, big_num, cmd_lbl, desc in kpis:
        add_solid_feature_card(
            slide,
            x=kx,
            y=2.62,
            w=4.20,
            h=2.50,
            bg_color=clr,
            badge=cmd_lbl,
            title=big_num,
            body=desc,
            title_size=23.0,
            body_size=14.0,
        )
        kx += 4.52

    # Baris Bawah: Tabel 8 Skenario UAT (PRD.md §8)
    uat_rows = [
        ["S1", "Login Web Admin, Dasbor 4 KPI, Master & Jadwal", "LULUS", "S5", "Wajah berbeda pada akun terdaftar → ditolak FACE_MISMATCH", "LULUS"],
        ["S2", "Login Mobile & Registrasi Wajah 3–5 foto oval (201)", "LULUS", "S6", "Pengajuan izin Karyawan & persetujuan atomik oleh Atasan", "LULUS"],
        ["S3", "Absen Masuk + Liveness 1/2–2/2 → HADIR / TERLAMBAT", "LULUS", "S7", "Koreksi absensi wajib alasan & unduh Laporan Rekap CSV", "LULUS"],
        ["S4", "Absen di luar radius kantor → ditolak OUT_OF_RADIUS", "LULUS", "S8", "Audit hasil evaluasi AI, paritas SHA-256, & analisis domain gap", "LULUS"],
    ]
    add_styled_table(
        slide,
        x=1.12,
        y=5.36,
        w=17.76,
        h=4.34,
        headers=["#", "Skenario UAT (PRD §8 — Samsung SM-A256E)", "Status", "#", "Skenario UAT (PRD §8 — Samsung SM-A256E)", "Status"],
        rows=uat_rows,
        col_widths=[0.85, 6.68, 1.35, 0.85, 6.68, 1.35],
        font_size=15.0,
        header_size=15.8,
        alignments=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER],
        bold_cols=(0, 2, 3, 5),
    )


def build_slide_20_kesimpulan_keterbatasan_saran(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = init_standard_slide(
        prs,
        layout,
        vault,
        slide_no=20,
        title="Kesimpulan, Keterbatasan, & Saran",
        subtitle="Capaian Faktual Proyek SIAKAR, Evaluasi Kritis Ilmiah, dan Peta Pengembangan",
    )

    # Kolom Kiri: 4 Poin Kesimpulan Utama
    add_rounded_card(slide, x=1.12, y=2.64, w=8.70, h=7.06, fill_color=C_NAVY, border_color=None, radius=0.03)
    add_textbox(slide, x=1.42, y=2.84, w=8.10, h=0.48, text="Empat Kesimpulan Utama", font_name=FONT_BOLD, font_size=22.0, color=C_WHITE, bold=True)
    tb_c = add_textbox(slide, x=1.42, y=3.44, w=8.10, h=6.08)
    concl_items = [
        [("1. Tata Kelola WBS & Kontrak Tunggal: ", FONT_BOLD, 16.0, RGBColor(0x86, 0xEF, 0xAC), True, False),
         ("Monorepo 4 jalur (T-101..T-408) & otoritas DECISIONS.md menuntaskan 100% kebutuhan BR-01..BR-07 tepat waktu.", FONT_BODY, 15.5, C_WHITE, False, False)],
        [("2. Kinerja Model AI Dari Nol & Paritas: ", FONT_BOLD, 16.0, RGBColor(0x86, 0xEF, 0xAC), True, False),
         ("CNN CosFace 128-d mencapai EER 0,1080 & ROC AUC 0,9588 (vs HOG EER 0,4210); detektor oval mencapai F1 0,9950 & AUC 0,9999 dengan paritas D-32 identik 100%.", FONT_BODY, 15.5, C_WHITE, False, False)],
        [("3. Arsitektur Otoritatif & Aman: ", FONT_BOLD, 16.0, RGBColor(0x86, 0xEF, 0xAC), True, False),
         ("Kombinasi TFLite on-device, Liveness L1, Mock GPS, X-Device-Id, Haversine, Crypt embedding, foto privat, & Dasbor Blade efektif mencegah kecurangan presensi.", FONT_BODY, 15.5, C_WHITE, False, False)],
        [("4. Kualitas Terverifikasi Menyeluruh: ", FONT_BOLD, 16.0, RGBColor(0x86, 0xEF, 0xAC), True, False),
         ("Lulus 50 PHPUnit (847 assertions), 44 Flutter test (0 isu analyze), 22 Pytest, serta 8/8 skenario UAT di perangkat fisik.", FONT_BODY, 15.5, C_WHITE, False, False)],
    ]
    add_rich_paragraphs(tb_c.text_frame, concl_items, space_after_pt=10.0, line_spacing=1.18)

    # Kanan Atas: Keterbatasan Sistem (Jujur & Ilmiah)
    add_rounded_card(slide, x=10.12, y=2.64, w=8.76, h=3.40, fill_color=C_WHITE, border_color=C_BORDER, border_pt=1.5, radius=0.03)
    add_textbox(slide, x=10.40, y=2.82, w=8.20, h=0.44, text="Keterbatasan Sistem Saat Ini", font_name=FONT_BOLD, font_size=20.0, color=C_RED_TXT, bold=True)
    tb_lim = add_textbox(slide, x=10.40, y=3.34, w=8.20, h=2.56)
    lim_items = [
        [("• Synthetic-to-Real Domain Gap: ", FONT_BOLD, 15.2, C_NAVY, True, False), ("Pelatihan murni sintetis DigiFace-1M sensitif terhadap derau sensor kamera nyata & pencahayaan backlight.", FONT_BODY, 15.0, C_BLACK, False, False)],
        [("• Cakupan Liveness L1: ", FONT_BOLD, 15.2, C_NAVY, True, False), ("Menolak foto diam sederhana, namun belum menahan serangan video replay layar resolusi tinggi atau topeng 3D.", FONT_BODY, 15.0, C_BLACK, False, False)],
        [("• Lingkup Operasional: ", FONT_BOLD, 15.2, C_NAVY, True, False), ("Membutuhkan koneksi daring aktif (online-only), khusus Android, & belum memakai atestasi Play Integrity untuk perangkat root.", FONT_BODY, 15.0, C_BLACK, False, False)],
    ]
    add_rich_paragraphs(tb_lim.text_frame, lim_items, space_after_pt=5.0, line_spacing=1.15)

    # Kanan Bawah: Saran Pengembangan Lanjutan
    add_rounded_card(slide, x=10.12, y=6.26, w=8.76, h=3.44, fill_color=C_GREEN, border_color=None, radius=0.03)
    add_textbox(slide, x=10.40, y=6.44, w=8.20, h=0.44, text="Saran Pengembangan Lanjutan", font_name=FONT_BOLD, font_size=20.0, color=C_WHITE, bold=True)
    tb_sar = add_textbox(slide, x=10.40, y=6.96, w=8.20, h=2.60)
    sar_items = [
        [("• Fine-Tuning Citra Nyata Berizin & Liveness L2 Pasif ", FONT_BOLD, 15.2, C_WHITE, True, False), ("(deteksi pola moiré layar & kedipan mikro).", FONT_BODY, 15.0, RGBColor(0xF1, 0xF5, 0xF9), False, False)],
        [("• Play Integrity API, Push Notification FCM, & Signed Offline Queue ", FONT_BOLD, 15.2, C_WHITE, True, False), ("untuk area sinyal lemah.", FONT_BODY, 15.0, RGBColor(0xF1, 0xF5, 0xF9), False, False)],
        [("• Tabel Audit Trail Khusus, Ekspor XLSX/PDF, & Integrasi Payroll/Lembur.", FONT_BOLD, 15.2, C_WHITE, True, False)],
    ]
    add_rich_paragraphs(tb_sar.text_frame, sar_items, space_after_pt=7.0, line_spacing=1.16)


def build_slide_21_penutup(prs: Presentation, layout: Any, vault: VectorAssetVault) -> None:
    slide = prs.slides.add_slide(layout)
    set_slide_background(slide, C_BG)
    vault.place("top_dots", slide, x_in=10.05, y_in=1.30, w_in=3.51, h_in=0.85)
    vault.place("question_bubble", slide)
    vault.place("closing_illust", slide)
    vault.place("bottom_grid", slide)
    vault.place("green_arrow", slide, x_in=1.12, y_in=4.84, w_in=0.88, h_in=0.88)

    add_textbox(
        slide,
        x=1.12,
        y=1.08,
        w=8.60,
        h=3.30,
        text="Terima Kasih\nAtas Perhatiannya",
        font_name=FONT_HEADING,
        font_size=68.0,
        color=C_NAVY,
        bold=True,
        line_spacing=1.08,
    )
    add_textbox(
        slide,
        x=2.24,
        y=4.74,
        w=7.30,
        h=1.08,
        text="Sesi Tanya Jawab & Demo Langsung Sistem SIAKAR",
        font_name=FONT_BOLD,
        font_size=26.0,
        color=C_BLACK,
        bold=True,
        anchor=MSO_ANCHOR.MIDDLE,
    )

    # Kartu Identitas Kelompok 9 & Repositori GitHub
    add_rounded_card(slide, x=1.12, y=6.18, w=9.20, h=3.48, fill_color=C_WHITE, border_color=C_BORDER, border_pt=1.5, radius=0.04)
    add_textbox(
        slide,
        x=1.40,
        y=6.36,
        w=8.65,
        h=0.50,
        text="Kelompok 9  |  Kelas D4RPL.2C — Politeknik Negeri Indramayu",
        font_name=FONT_BOLD,
        font_size=19.0,
        color=C_NAVY,
        bold=True,
    )
    add_textbox(
        slide,
        x=1.40,
        y=7.00,
        w=8.65,
        h=1.16,
        text="Ahmad Yusuf (2305058)  •  Irwan Afandi (2305066)\nNurmala Rahmawati (2305077)  •  Tiara Sifani (2305083)",
        font_name=FONT_BODY,
        font_size=18.0,
        color=C_BLACK,
        line_spacing=1.28,
    )

    add_rounded_card(slide, x=1.40, y=8.34, w=8.65, h=1.02, fill_color=C_NAVY, border_color=None, radius=0.05)
    add_textbox(
        slide,
        x=1.62,
        y=8.42,
        w=8.20,
        h=0.86,
        text="Repositori Monorepo GitHub:\nhttps://github.com/irwanafandi8/SIAKAR",
        font_name=FONT_BOLD,
        font_size=17.5,
        color=C_WHITE,
        bold=True,
        anchor=MSO_ANCHOR.MIDDLE,
        line_spacing=1.20,
    )


# =============================================================================
# VERIFIKASI BOUNDING-BOX, RASIO GAMBAR, & KEBERSIHAN KLAIM OUT-OF-SCOPE
# =============================================================================
def verify_presentation(pptx_path: Path) -> None:
    prs = Presentation(str(pptx_path))
    w_max = prs.slide_width.inches
    h_max = prs.slide_height.inches
    assert abs(w_max - 20.0) < 0.01 and abs(h_max - 11.25) < 0.01, f"Ukuran slide bukan 20x11.25: {w_max}x{h_max}"
    assert len(prs.slides) == TOTAL_SLIDES, f"Jumlah slide {len(prs.slides)} != {TOTAL_SLIDES}"

    forbidden_phrases = [
        "kelompok 2",
        "backend laravel atau node.js",
        "android/ios",
        "kuesioner",
        "bukan foto mentah",
        "kurang dari 5 detik",
        "3 kali gagal",
        "3x gagal",
    ]
    pic_count = 0
    min_font_seen = 999.0

    for s_idx, sl in enumerate(prs.slides, 1):
        for sh in sl.shapes:
            x, y, w, h = sh.left.inches, sh.top.inches, sh.width.inches, sh.height.inches
            # Abaikan pita dekorasi bawah (y ~ 10.08, h ~ 2.07)
            if not (abs(y - 10.08) < 0.15 and abs(w - 20.0) < 0.15):
                assert x >= -0.05 and (x + w) <= w_max + 0.05, f"Slide {s_idx} shape keluar batas X: {x}..{x+w}"
                assert y >= -0.05 and (y + h) <= 10.08, f"Slide {s_idx} shape menabrak pita bawah Y: {y}..{y+h} ({sh.name})"

            if sh.shape_type == 13:  # PICTURE
                pic_count += 1
                im_w, im_h = sh.image.size
                src_ratio = im_w / float(im_h)
                box_ratio = w / float(h)
                assert abs(src_ratio - box_ratio) / src_ratio < 0.005, (
                    f"Slide {s_idx} gambar gepeng: src={src_ratio:.4f} vs box={box_ratio:.4f}"
                )

            texts_to_check: List[str] = []
            if sh.has_text_frame:
                texts_to_check.append(sh.text_frame.text)
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.font.size is not None and r.text.strip():
                            min_font_seen = min(min_font_seen, r.font.size.pt)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        texts_to_check.append(cell.text)
                        for p in cell.text_frame.paragraphs:
                            for r in p.runs:
                                if r.font.size is not None and r.text.strip():
                                    min_font_seen = min(min_font_seen, r.font.size.pt)

            joined_low = " ".join(texts_to_check).lower()
            for bad in forbidden_phrases:
                assert bad not in joined_low, f"Slide {s_idx} masih memuat frasa terlarang '{bad}'"

    assert pic_count == 15, f"Jumlah PNG diagram/grafik tertanam diharapkan 15, aktual: {pic_count}"
    assert min_font_seen >= 13.5, f"Ukuran font terkecil terlalu kecil: {min_font_seen} pt"
    print(
        f"[VERIFIKASI LULUS] {pptx_path.name} ({pptx_path.stat().st_size:,} bytes) | "
        f"{len(prs.slides)} slide (20x11.25 in) | {pic_count} gambar PNG tertanam proporsional | "
        f"font minimum {min_font_seen:.1f} pt | 0 teks keluar batas | 0 klaim out-of-scope."
    )


def main() -> None:
    if not REF_PPTX.exists():
        raise FileNotFoundError(f"Berkas PPTX acuan tidak ditemukan: {REF_PPTX}")

    prs = Presentation(str(REF_PPTX))
    blank_layout = prs.slides[0].slide_layout
    vault = VectorAssetVault(prs)
    clear_existing_slides(prs)

    build_slide_01_cover(prs, blank_layout, vault)
    build_slide_02_latar_belakang(prs, blank_layout, vault)
    build_slide_03_business_requirements(prs, blank_layout, vault)
    build_slide_04_tujuan_dan_lingkup(prs, blank_layout, vault)
    build_slide_05_aktor_dan_kebutuhan(prs, blank_layout, vault)
    build_slide_06_manajemen_proyek(prs, blank_layout, vault)
    build_slide_07_arsitektur_sistem(prs, blank_layout, vault)
    build_slide_08_usecase_dan_activity(prs, blank_layout, vault)
    build_slide_09_dfd_0_dan_1(prs, blank_layout, vault)
    build_slide_10_dfd_level_2(prs, blank_layout, vault)
    build_slide_11_flowchart_ai(prs, blank_layout, vault)
    build_slide_12_sequence_diagrams(prs, blank_layout, vault)
    build_slide_13_erd_12_tabel(prs, blank_layout, vault)
    build_slide_14_class_diagram(prs, blank_layout, vault)
    build_slide_15_web_admin(prs, blank_layout, vault)
    build_slide_16_mobile_android(prs, blank_layout, vault)
    build_slide_17_eksperimen_ai(prs, blank_layout, vault)
    build_slide_18_detektor_dan_paritas(prs, blank_layout, vault)
    build_slide_19_pengujian_dan_uat(prs, blank_layout, vault)
    build_slide_20_kesimpulan_keterbatasan_saran(prs, blank_layout, vault)
    build_slide_21_penutup(prs, blank_layout, vault)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    verify_presentation(OUT_PPTX)


if __name__ == "__main__":
    main()
