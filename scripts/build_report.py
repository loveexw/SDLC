# -*- coding: utf-8 -*-
"""
Builds the Lab 6 report DOCX for SecureBooking (Аксак В. С., гр. 434701)
strictly following BSUIR STP 01-2024 & the reference Lab 6 PDF structure:
  - Title page
  - Table of Contents (auto-updated via Word TOC + TC fields)
  - ВВЕДЕНИЕ
  - 1 ТЕОРЕТИЧЕСКИЕ СВЕДЕНИЯ (1.1 – 1.3)
  - 2 ВЫПОЛНЕНИЕ ЛАБОРАТОРНОЙ РАБОТЫ (2.1 – 2.7)
  - 3 АНАЛИЗ ИЗМЕНЕНИЙ В РЕПОЗИТОРИИ
  - ЗАКЛЮЧЕНИЕ
  - СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ
  - ПРИЛОЖЕНИЯ А – В (3 full-page static UML diagrams)
"""

import os
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

BASE_DIR = r"C:\Users\Nikita\.gemini\antigravity\scratch\securebooking-lab6"
DIAG_DIR = os.path.join(BASE_DIR, "diagrams")
OUT_DOCX = os.path.join(BASE_DIR, "Отчёт_ЛР6_Аксак_434701.docx")


def set_cell_borders(cell, border_sz="4", color="000000"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{border_sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="{border_sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="{border_sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="{border_sz}" w:space="0" w:color="{color}"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)


def set_table_no_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        f'  <w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_cell_margins(cell, top=50, bottom=50, left=75, right=75):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:left w:w="{left}" w:type="dxa"/>'
        f'  <w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))


def add_page_number_footer(section):
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.first_line_indent = Cm(0)

    run = p.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    fld1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
    instr = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>')
    fld2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>')
    fld3 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)
    run._r.append(fld3)


def enable_auto_update_fields(doc):
    settings = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)


def configure_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), "Times New Roman")
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    for level, left_indent_cm in ((1, 0.0), (2, 0.65)):
        style_name = f"TOC {level}"
        try:
            st = doc.styles[style_name]
        except KeyError:
            st = doc.styles.add_style(style_name, 1)
        st.font.name = "Times New Roman"
        st.font.size = Pt(14)
        st.font.bold = False
        st.font.color.rgb = RGBColor(0, 0, 0)
        st_rPr = st.element.get_or_add_rPr()
        st_rFonts = st_rPr.find(qn("w:rFonts"))
        if st_rFonts is None:
            st_rFonts = OxmlElement("w:rFonts")
            st_rPr.insert(0, st_rFonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            st_rFonts.set(qn(attr), "Times New Roman")
        st.paragraph_format.left_indent = Cm(left_indent_cm)
        st.paragraph_format.first_line_indent = Cm(0)
        st.paragraph_format.space_before = Pt(0)
        st.paragraph_format.space_after = Pt(2)
        st.paragraph_format.line_spacing = 1.15


def add_tc_field(paragraph, toc_text, level=1):
    safe_text = toc_text.replace('"', '\\"')
    run = paragraph.add_run()
    fld1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
    instr = parse_xml(
        f'<w:instrText {nsdecls("w")} xml:space="preserve"> TC "{safe_text}" \\f C \\l "{level}" </w:instrText>'
    )
    fld2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)


def add_body(doc, text, bold_prefix=None, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
             space_before=0, space_after=0):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.first_line_indent = Cm(1.25) if indent else Cm(0)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(14)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    return p


def add_struct_heading(doc, text, toc_title=None, new_page=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(14)
    p.paragraph_format.keep_with_next = True
    if new_page:
        p.paragraph_format.page_break_before = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(0, 0, 0)
    if toc_title:
        add_tc_field(p, toc_title, level=1)
    return p


def add_section_heading(doc, text, toc_title, new_page=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.keep_with_next = True
    if new_page:
        p.paragraph_format.page_break_before = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(0, 0, 0)
    add_tc_field(p, toc_title, level=1)
    return p


def add_subsection_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(0, 0, 0)
    add_tc_field(p, text, level=2)
    return p


def set_table_fixed_width(table, col_widths_cm):
    total_dxa = sum(int(round(w * 567)) for w in col_widths_cm)
    tblPr = table._tbl.tblPr
    for old in list(tblPr):
        if old.tag in (qn("w:tblW"), qn("w:tblLayout")):
            tblPr.remove(old)
    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>'))
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))

    tblGrid = table._tbl.tblGrid
    if tblGrid is not None:
        table._tbl.remove(tblGrid)
    new_grid = OxmlElement("w:tblGrid")
    for w in col_widths_cm:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(round(w * 567))))
        new_grid.append(gc)
    table._tbl.insert(1, new_grid)


def set_cell_width_dxa(cell, width_cm):
    dxa = int(round(width_cm * 567))
    tcPr = cell._tc.get_or_add_tcPr()
    for old in list(tcPr):
        if old.tag == qn("w:tcW"):
            tcPr.remove(old)
    tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{dxa}" w:type="dxa"/>'))


def add_table(doc, title, headers, rows, col_widths_cm, col_aligns=None, font_size=11):
    tp = doc.add_paragraph()
    tp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    tp.paragraph_format.first_line_indent = Cm(0)
    tp.paragraph_format.space_before = Pt(8)
    tp.paragraph_format.space_after = Pt(3)
    tp.paragraph_format.keep_with_next = True
    tr = tp.add_run(title)
    tr.font.name = "Times New Roman"
    tr.font.size = Pt(14)

    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_fixed_width(table, col_widths_cm)

    hdr_row = table.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for j, htext in enumerate(headers):
        cell = hdr_row.cells[j]
        set_cell_width_dxa(cell, col_widths_cm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_borders(cell)
        set_cell_margins(cell, top=48, bottom=48, left=70, right=70)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(htext)
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)

    for row_data in rows:
        row = table.add_row()
        set_row_cant_split(row)
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            set_cell_width_dxa(cell, col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_borders(cell)
            set_cell_margins(cell, top=42, bottom=42, left=70, right=70)
            p = cell.paragraphs[0]
            align = WD_ALIGN_PARAGRAPH.LEFT
            if col_aligns and j < len(col_aligns):
                align = col_aligns[j]
            p.alignment = align
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return table


def add_figure(doc, img_path, caption, width_cm=16.2):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.first_line_indent = Cm(0)
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(img_path, width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.first_line_indent = Cm(0)
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    r = p_cap.add_run(caption)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)


def add_code_box(doc, title, code_text, font_size=9.5):
    tp = doc.add_paragraph()
    tp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    tp.paragraph_format.first_line_indent = Cm(0)
    tp.paragraph_format.space_before = Pt(8)
    tp.paragraph_format.space_after = Pt(3)
    tp.paragraph_format.keep_with_next = True
    r = tp.add_run(title)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)

    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_fixed_width(table, [16.5])
    cell = table.cell(0, 0)
    set_cell_width_dxa(cell, 16.5)
    set_cell_borders(cell, border_sz="4", color="000000")
    set_cell_margins(cell, top=75, bottom=75, left=110, right=110)
    lines = code_text.strip("\n").split("\n")
    for idx, line in enumerate(lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(font_size)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)


def add_toc_field(doc):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    fld1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin" w:dirty="true"/>')
    instr = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> TOC \\f C \\l "1-2" \\h \\z </w:instrText>')
    fld2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>')
    fld3 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)
    t = OxmlElement("w:t")
    t.text = "Обновите поле содержания в Microsoft Word."
    run._r.append(t)
    run._r.append(fld3)


def add_appendix_diagram(doc, letter, subtitle, img_path, width_cm=16.5):
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.first_line_indent = Cm(0)
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(6)
    p1.paragraph_format.keep_with_next = True
    p1.paragraph_format.page_break_before = True
    r1 = p1.add_run(f"ПРИЛОЖЕНИЕ {letter}\n(обязательное)\n{subtitle}")
    r1.bold = True
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(14)
    r1.font.color.rgb = RGBColor(0, 0, 0)
    add_tc_field(p1, f"Приложение {letter} (обязательное) {subtitle}", level=1)

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.first_line_indent = Cm(0)
    p_img.paragraph_format.space_before = Pt(12)
    p_img.paragraph_format.space_after = Pt(0)
    run = p_img.add_run()
    run.add_picture(img_path, width=Cm(width_cm))


def build_report():
    doc = Document()
    configure_styles(doc)
    enable_auto_update_fields(doc)

    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(1.5)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.footer_distance = Cm(1.0)
    add_page_number_footer(sec)

    # =========================================================================
    # СТРАНИЦА 1: ТИТУЛЬНЫЙ ЛИСТ (1-в-1 по образцу PDF ЛР6)
    # =========================================================================
    def title_line(text, align=WD_ALIGN_PARAGRAPH.CENTER, bold=False, sb=0, sa=0):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        r.bold = bold
        r.font.name = "Times New Roman"
        r.font.size = Pt(14)
        return p

    title_line("Министерство образования Республики Беларусь", sa=12)
    title_line("Учреждение образования")
    title_line("БЕЛОРУССКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ")
    title_line("ИНФОРМАТИКИ И РАДИОЭЛЕКТРОНИКИ", sa=18)

    title_line("Факультет компьютерных систем и сетей", align=WD_ALIGN_PARAGRAPH.LEFT, sa=12)
    title_line("Кафедра электронных вычислительных машин", align=WD_ALIGN_PARAGRAPH.LEFT, sa=12)
    title_line("Жизненный цикл разработки программного обеспечения", align=WD_ALIGN_PARAGRAPH.LEFT, sa=72)

    title_line("ОТЧЕТ")
    title_line("по лабораторной работе №6")
    title_line("на тему", sa=14)
    title_line("МОДЕЛИРОВАНИЕ СТАТИЧЕСКОЙ СТРУКТУРЫ СИСТЕМЫ")
    title_line("НА ЯЗЫКЕ UML", sa=96)

    sig_tbl = doc.add_table(rows=2, cols=2)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_no_borders(sig_tbl)
    sig_rows = [
        ("Студент гр. 434701", "В. С. Аксак"),
        ("Преподаватель", "О. М. Внук"),
    ]
    for idx, (left_t, right_t) in enumerate(sig_rows):
        row = sig_tbl.rows[idx]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Cm(11.5)
        c1.width = Cm(5.0)
        for c, txt, al in ((c0, left_t, WD_ALIGN_PARAGRAPH.LEFT), (c1, right_t, WD_ALIGN_PARAGRAPH.RIGHT)):
            p = c.paragraphs[0]
            p.alignment = al
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(14)
            r = p.add_run(txt)
            r.font.name = "Times New Roman"
            r.font.size = Pt(14)

    title_line("Минск 2026", sb=96)

    # =========================================================================
    # СТРАНИЦА 2: СОДЕРЖАНИЕ
    # =========================================================================
    add_struct_heading(doc, "СОДЕРЖАНИЕ", toc_title=None, new_page=True)
    add_toc_field(doc)

    # =========================================================================
    # СТРАНИЦА 3: ВВЕДЕНИЕ
    # =========================================================================
    add_struct_heading(doc, "ВВЕДЕНИЕ", toc_title="Введение", new_page=True)

    add_body(doc,
        "Цель лабораторной работы – изучить приёмы работы со средствами "
        "проектирования на языке UML и научиться строить диаграммы классов, "
        "компонентов и развёртывания, отражающие статическую структуру программной "
        "системы.")
    add_body(doc,
        "Работа продолжает лабораторные работы № 3 – № 5. В лабораторной работе "
        "№ 3 сформулированы требования к системе бронирования переговорных комнат с "
        "криптографической защитой персональных данных SecureBooking (SRS v0.4), в "
        "работе № 4 разработаны описание дизайна (SDD), записи архитектурных решений "
        "(ADR) и согласованный план реализации v3, а в работе № 5 построены "
        "поведенческие диаграммы UML на сквозном сценарии бронирования переговорной "
        "комнаты (прецедент UC-03).")
    add_body(doc,
        "Если диаграммы поведения отвечают на вопрос, как система реагирует на "
        "события во времени, то структурные диаграммы UML показывают её статическое "
        "устройство: состав классов и интерфейсов, декомпозицию на заменяемые "
        "программные компоненты с портами и физическую упаковку артефактов для "
        "развёртывания.")
    add_body(doc,
        "В соответствии с заданием все три структурные диаграммы разработаны для "
        "подсистемы «Бронирование переговорных комнат» (валидация рабочего диапазона "
        "слота BR-01, проверка лимита пяти активных броней BR-02, транзакционная "
        "проверка конфликта BR-03, шифрование персональных данных AES-256-GCM через "
        "криптосервис KMS/Vault и атомарный аудит операций). Исходные модели "
        "выполнены в редакторе draw.io в текстовом формате XML, экспортированы в "
        "форматы PDF и PNG, внесены в описание дизайна версии 1.2 и связаны с "
        "записями архитектурных решений через идентификаторы.")
    add_body(doc,
        "Работа ведётся в учебном репозитории SDLC на GitHub (loveexw/SDLC) в "
        "отдельной ветке lab6, а разработка основного функционала продолжается по "
        "согласованному плану v3 (итерация 2: реализация и тестирование модулей "
        "бронирования, криптосервиса и аудита).")
    add_body(doc,
        "В первом разделе изложены теоретические сведения о диаграммах классов, "
        "компонентов и развёртывания UML. Во втором разделе описано выполнение "
        "работы, обновление документации и разработка функционала итерации, в "
        "третьем выполнен анализ изменений в репозитории.")

    # =========================================================================
    # РАЗДЕЛ 1: ТЕОРЕТИЧЕСКИЕ СВЕДЕНИЯ (ровно 2 полные страницы: стр. 4–5)
    # =========================================================================
    add_section_heading(doc, "1 ТЕОРЕТИЧЕСКИЕ СВЕДЕНИЯ",
                        toc_title="1 Теоретические сведения", new_page=True)

    add_subsection_heading(doc, "1.1 Диаграммы классов UML")
    add_body(doc,
        "Диаграмма классов является центральной структурной диаграммой языка UML и "
        "служит для представления статической логической структуры объектно-ориентированной "
        "системы. Основными элементами диаграммы классов выступают классы, интерфейсы, "
        "пакеты и связи (отношения) между ними [1].")
    add_body(doc,
        "Класс изображается прямоугольником, разделённым горизонтальными линиями на "
        "три секции: имя класса (при необходимости со стереотипом, например «interface», "
        "и именем пространства имён), список атрибутов и список операций. При отсутствии "
        "атрибутов или на обзорном уровне детализации соответствующие секции могут "
        "опускаться [2].")
    add_body(doc,
        "Общий формат описания атрибута имеет вид: [видимость] [/] имя [: тип] "
        "[кратность] [= значение_по_умолчанию] [{свойства}]. Видимость задаётся "
        "символами «+» (открытый), «–» (закрытый), «#» (защищённый) и «~» (видимый в "
        "пределах пакета). Общий формат операции: [видимость] [/] имя ([список_параметров]) "
        "[: тип_возврата] [{свойства}]. Подчёркивание имени обозначает статический член "
        "класса, а стереотип «create» – конструктор [2].")
    add_body(doc,
        "При проектировании выделяют конструкторы, модификаторы состояния, селекторы "
        "и переопределённые операции интерфейсов. Операции определяются по обязанностям "
        "класса на диаграммах последовательности и активности с соблюдением высокой "
        "связности, слабого зацепления и принципа единой ответственности [3].")
    add_body(doc,
        "Между классами устанавливаются шесть видов связей: ассоциация (сплошная "
        "линия), агрегация (сплошная линия с незакрашенным ромбом у целого), "
        "композиция (закрашенный ромб – строгое владение), обобщение (сплошная линия "
        "с незакрашенным треугольником – наследование), реализация интерфейса "
        "(штриховая линия с незакрашенным треугольником) и зависимость (штриховая "
        "стрелка, часто со стереотипом «use») [1].")

    add_subsection_heading(doc, "1.2 Диаграммы компонентов UML")
    add_body(doc,
        "Диаграмма компонентов описывает модульную архитектуру системы на уровне "
        "программных компонентов и их взаимодействий через формальные интерфейсы. "
        "Она показывает, как логические классы объединяются в самостоятельные "
        "заменяемые подсистемы, скрывая детали внутренней реализации [2].")
    add_body(doc,
        "Основным элементом является компонент – автономный модуль, изображаемый "
        "прямоугольником со значком компонента в правом верхнем углу либо со "
        "стереотипом «component». Граница моделируемой подсистемы оформляется рамкой "
        "UML с заголовком в левом верхнем углу.")
    add_body(doc,
        "Точки взаимодействия компонента обозначаются портами (квадратами на "
        "границе). Предоставляемый интерфейс изображается окружностью («шар»), а "
        "требуемый – полуокружностью («гнездо»). Соединение «шар – гнездо» образует "
        "соединитель сборки (assembly connector). При прямом использовании конфигурации, "
        "сертификатов или вспомогательной службы применяется штриховая стрелка "
        "зависимости между портами [2].")

    add_subsection_heading(doc, "1.3 Диаграммы развёртывания UML")
    add_body(doc,
        "Диаграмма развёртывания моделирует физическое представление программного "
        "обеспечения: распределение исполняемых артефактов, конфигурационных файлов и "
        "библиотек в составе установочных пакетов, архивов и вычислительных узлов, а "
        "также их связь с логическими компонентами системы [1].")
    add_body(doc,
        "Основными элементами выступают артефакты (стереотипы «artifact», «file», "
        "«library» и значок документа с шестерёнками для библиотек), каталоги "
        "(«folder») и отношения манифестации. Отношение манифестации изображается "
        "штриховой стрелкой со стереотипом «manifest» от физического артефакта к "
        "логическому компоненту UML [2]. Согласно заданию к лабораторной работе № 6 "
        "необходимо дополнить документацию SDD и ADR диаграммами классов, компонентов "
        "и развёртывания, продолжить разработку по плану и зафиксировать результаты "
        "в Git [4].")

    # =========================================================================
    # РАЗДЕЛ 2: ВЫПОЛНЕНИЕ ЛАБОРАТОРНОЙ РАБОТЫ
    # =========================================================================
    add_section_heading(doc, "2 ВЫПОЛНЕНИЕ ЛАБОРАТОРНОЙ РАБОТЫ",
                        toc_title="2 Выполнение лабораторной работы", new_page=True)

    # --- 2.1 ---
    add_subsection_heading(doc, "2.1 Подготовка ветки и разработка диаграмм")
    add_body(doc,
        "Работа выполнялась в новой ветке lab6, созданной от основной ветви main "
        "после слияния результатов лабораторной работы № 5. В каталог docs/uml "
        "добавлены три статические диаграммы подсистемы бронирования в форматах "
        "drawio, PDF и PNG. Кроме того, обновлены описание дизайна docs/sdd.md "
        "(версия 1.2), записи архитектурных решений в каталоге docs/adr, журнал хода "
        "реализации docs/plan/progress.md и расширен исходный код подсистемы "
        "бронирования с тестами в каталоге src.")
    add_body(doc,
        "Все три диаграммы выполнены в среде draw.io в строгом соответствии с "
        "эталонным оформлением: диаграмма классов использует цветовое разграничение "
        "внешних интерфейсов/библиотек и прикладных классов, диаграмма компонентов "
        "оформлена в рамке UML с портами, соединителями «шар – гнездо» и штриховыми "
        "зависимостями, а диаграмма развёртывания показывает иерархию артефактов с "
        "отношением манифестации «manifest» к компонентам. Фрагмент XML-описания "
        "диаграммы классов и построенное по нему изображение показаны на рисунке 2.1.")

    add_figure(doc,
        os.path.join(DIAG_DIR, "xml_preview.png"),
        "Рисунок 2.1 – XML-описание и изображение диаграммы классов",
        width_cm=16.2)

    add_body(doc,
        "Хранение исходных файлов моделей в текстовом формате XML (.drawio) и "
        "копий в форматах PDF и PNG обеспечивает наглядную построчную проверку "
        "изменений в запросах на слияние и высокое качество печати без потерь при "
        "масштабировании.")

    # --- 2.2 ---
    add_subsection_heading(doc, "2.2 Диаграмма классов подсистемы бронирования")
    add_body(doc,
        "Диаграмма классов моделирует статическую структуру подсистемы "
        "«Бронирование переговорных комнат» системы SecureBooking (прецедент UC-03 "
        "со связанными UC-02, UC-04, UC-05, UC-06 и UC-07), связывая веб-слой "
        "(securebooking::web), доменный слой бронирования (securebooking::booking), "
        "криптографический слой (securebooking::crypto) и слой аудита "
        "(securebooking::audit). В соответствии с эталонным стилем внешние "
        "библиотечные классы и интерфейсы выделены светло-голубой заливкой, а "
        "прикладные классы SecureBooking – белой. Диаграмма классов представлена на "
        "рисунке 2.2 и в полном размере вынесена в приложение А.")

    add_figure(doc,
        os.path.join(DIAG_DIR, "Приложение_А_Диаграмма_классов.png"),
        "Рисунок 2.2 – Диаграмма классов подсистемы бронирования переговорных",
        width_cm=16.5)

    add_body(doc,
        "На веб-уровне контроллер BookingController принимает запросы поиска "
        "свободных комнат (getFreeRooms), создания (createBooking) и отмены "
        "(cancelBooking) бронирования, опираясь на валидатор SlotValidator (правила "
        "BR-01 и BR-04: рабочие часы 08:00–20:00, горизонт планирования 30 суток, "
        "запрет отмены сотрудником менее чем за 1 ч до начала). Обработчик "
        "BookingExceptionHandler наследует базовый класс Spring "
        "ResponseEntityExceptionHandler и формирует ответ 409 Conflict с перечнем "
        "ближайших свободных слотов при возникновении SlotConflictException.")
    add_body(doc,
        "В доменном слое BookingService контролирует лимит пяти активных броней "
        "(MAX_ACTIVE_BOOKINGS = 5) и таймаут подтверждения 30 мин "
        "(CONFIRM_TIMEOUT_MIN = 30), обращается к репозиторию BookingRepository "
        "(наследнику JpaRepository) в рамках изолированной транзакции БД, вызывает "
        "шифрование персональных данных через интерфейс CryptoService и фиксирует "
        "операции в AuditLogService. Реализация VaultCryptoService инкапсулирует "
        "взаимодействие с внешним клиентом KmsVaultClient по алгоритму AES-256-GCM. "
        "Основные классы и интерфейсы перечислены в таблице 2.1.")

    class_rows = [
        ("org.springframework.web::\nResponseEntityExceptionHandler", "Spring Web", "Базовый обработчик HTTP-исключений с формированием ответа ResponseEntity"),
        ("securebooking::web::\nBookingExceptionHandler", "Веб (web)", "Перехват конфликта слота (409 Conflict с альтернативами) и превышения лимита броней"),
        ("securebooking::web::\nBookingController", "Веб (web)", "Обработка запросов GET /rooms, POST /bookings и DELETE /bookings/{id}"),
        ("securebooking::booking::\nSlotValidator", "Домен (booking)", "Валидация рабочего интервала 08:00–20:00, горизонта 30 суток (BR-01) и порога отмены 1 ч (BR-04)"),
        ("securebooking::booking::\nBookingService", "Домен (booking)", "Оркестрация поиска комнат, проверки лимита (5 броней), транзакции БД, шифрования и аудита"),
        ("securebooking::crypto::\nCryptoService", "Интерфейс (crypto)", "Контракт аутентифицированного шифрования и расшифрования персональных данных (NFR-01)"),
        ("securebooking::crypto::\nVaultCryptoService", "Крипто (crypto)", "Реализация CryptoService алгоритмом AES-256-GCM с привязкой к ключу KMS/Vault"),
        ("vault::kms::\nKmsVaultClient", "Внешняя библиотека", "Изолированный клиент управления ключами с тайм-аутом 2000 мс (методы {final})"),
        ("securebooking::audit::\nAuditLogService", "Аудит (audit)", "Атомарная регистрация событий создания, подтверждения и отмены в таблице audit_log (NFR-02)"),
        ("org.springframework.data::\nJpaRepository", "Интерфейс Spring Data", "Базовый интерфейс CRUD-операций доступа к реляционной БД PostgreSQL 16"),
        ("securebooking::booking::\nBookingRepository", "Интерфейс (booking)", "Подсчёт активных броней, транзакционная проверка пересечений и поиск просроченных заявок"),
        ("securebooking::booking::\nBooking", "Сущность JPA (booking)", "Доменная сущность бронирования с шифртекстом ПДн и пятисостоятельным автоматом"),
    ]
    add_table(doc,
        "Таблица 2.1 – Основные классы и интерфейсы подсистемы бронирования",
        ["Класс / интерфейс", "Слой", "Назначение в сценарии бронирования"],
        class_rows,
        [5.6, 3.1, 7.8],
        font_size=10)

    add_body(doc,
        "Использованные на диаграмме типы связей UML и их архитектурный смысл "
        "сведены в таблицу 2.2.")

    rel_rows = [
        ("Обобщение", "BookingExceptionHandler → ResponseEntityExceptionHandler;\nBookingRepository → JpaRepository", "Наследование механизма обработки HTTP-ошибок Spring Web и базовых CRUD-методов Spring Data"),
        ("Реализация интерфейса", "VaultCryptoService ╌▷ CryptoService", "Слабая связность бизнес-логики и конкретного криптопровайдера (подмена заглушкой в тестах)"),
        ("Агрегация", "BookingController ◇─ BookingService, SlotValidator;\nBookingService ◇─ BookingRepository, CryptoService, AuditLogService;\nVaultCryptoService ◇─ KmsVaultClient", "Внедрение зависимостей (DI) между компонентами слоёв с независимым жизненным циклом сервисов"),
        ("Зависимость («use»)", "BookingController ╌> BookingExceptionHandler;\nBookingRepository ╌> Booking;\nBookingService ╌> Booking", "Обработка исключений веб-слоя и управление доменной сущностью бронирования"),
    ]
    add_table(doc,
        "Таблица 2.2 – Связи между классами на диаграмме классов",
        ["Тип связи UML", "Связанные элементы", "Назначение"],
        rel_rows,
        [3.1, 6.7, 6.7],
        font_size=10)

    # --- 2.3 ---
    add_subsection_heading(doc, "2.3 Диаграмма компонентов подсистемы бронирования")
    add_body(doc,
        "Диаграмма компонентов раскрывает модульное разбиение подсистемы "
        "бронирования и контракты взаимодействия между браузером сотрудника, "
        "обратным прокси nginx, модулями приложения SecureBooking, криптосервисом "
        "KMS/Vault, базой данных PostgreSQL 16 и системным журналом Logback. В "
        "соответствии с эталонным оформлением схема заключена в рамку UML "
        "«Бронирование в системе SecureBooking», все десять компонентов снабжены "
        "значком компонента в правом верхнем углу и квадратными портами, сервисные "
        "связи выполнены соединителями «шар – гнездо», а прямые зависимости от "
        "сертификатов, конфигурации, криптосервиса и аудита – штриховыми стрелками "
        "между портами. Диаграмма изображена на рисунке 2.3 и вынесена в "
        "приложение Б.")

    add_figure(doc,
        os.path.join(DIAG_DIR, "Приложение_Б_Диаграмма_компонентов.png"),
        "Рисунок 2.3 – Диаграмма компонентов подсистемы бронирования SecureBooking",
        width_cm=16.5)

    add_body(doc,
        "Веб-браузер отображает форму расписания и передаёт запросы по защищённому "
        "каналу IHttpsBooking на обратный прокси nginx, завершающий TLS-соединение "
        "с сертификатами fullchain.pem и privkey.pem и проксирующий обращения по "
        "внутреннему интерфейсу IHttpBookingApi в веб-контроллер BookingController. "
        "Контроллер читает параметры правил BR-01 – BR-05 из конфигурации "
        "application.yml, обращается к сервису бронирования через IBookingService и "
        "к службе аудита через IAuditService.")
    add_body(doc,
        "Сервис бронирования и транзакций взаимодействует с изолированным "
        "криптосервисом KMS/Vault (AES-256-GCM) для шифрования ПДн, обращается к "
        "службе аудита для фиксации операций и работает с таблицами booking, rooms и "
        "audit_log базы данных PostgreSQL 16 через интерфейс IBookingDB. Служба "
        "аудита записывает технические события и сбои в ротируемый системный журнал "
        "Logback (/var/log/securebooking) через ILogWriter. Характеристика "
        "интерфейсов и зависимостей приведена в таблице 2.3.")

    comp_rows = [
        ("IHttpsBooking", "Веб-браузер → Обратный прокси (nginx)", "Передача запросов расписания и заявок бронирования по HTTPS/TLS"),
        ("IHttpBookingApi", "Обратный прокси (nginx) → Веб-контроллер", "Проксирование REST/MVC запросов GET /rooms и POST /bookings"),
        ("IBookingService", "Веб-контроллер → Сервис бронирования", "Поиск свободных комнат, проверка лимитов, транзакция создания и отмена"),
        ("IAuditService", "Веб-контроллер → Служба аудита", "Передача контекста инициатора и фиксация операций аудита (UC-05)"),
        ("IBookingDB", "Сервис бронирования → PostgreSQL 16", "Изолированная транзакция проверки конфликтов, вставка booking и audit_log"),
        ("ILogWriter", "Служба аудита → Системный журнал Logback", "Запись структурированных диагностических логов и технических сбоев (Е1)"),
        ("Зависимость (порты)", "nginx ╌> TLS; Контроллер ╌> application.yml; Сервис ╌> KMS/Vault, Аудит", "Чтение ключей TLS, бизнес-параметров, шифрование ПДн и атомарный аудит"),
    ]
    add_table(doc,
        "Таблица 2.3 – Интерфейсы и зависимости диаграммы компонентов",
        ["Интерфейс / связь", "Потребитель → Поставщик", "Назначение"],
        comp_rows,
        [3.4, 5.5, 7.6],
        font_size=10.5)

    # --- 2.4 ---
    add_subsection_heading(doc, "2.4 Диаграмма развёртывания подсистемы бронирования")
    add_body(doc,
        "Диаграмма развёртывания отражает физический состав установочных "
        "артефактов подсистемы бронирования и их манифестацию в исполняемые "
        "компоненты. Оформление воспроизводит эталонную нотацию задания: верхнюю "
        "часть занимают контейнерные артефакты «artifact» с вложенными каталогами "
        "«folder», файлами «file», библиотеками «library» и графическим знаком "
        "библиотечного артефакта с шестерёнками, а в нижней части показаны "
        "реализуемые компоненты «component» с портами, предоставляемым интерфейсом "
        "IBookingPage и соединителями сборки. Диаграмма приведена на рисунке 2.4 и "
        "вынесена в приложение В.")

    add_figure(doc,
        os.path.join(DIAG_DIR, "Приложение_В_Диаграмма_развертывания.png"),
        "Рисунок 2.4 – Диаграмма развёртывания подсистемы бронирования SecureBooking",
        width_cm=16.5)

    add_body(doc,
        "Конфигурационный комплект узла securebooking-host-config.tar.gz объединяет "
        "каталог /etc/nginx с правилами проксирования securebooking.conf и "
        "подкаталогом ssl (сертификат fullchain.pem), а также каталог "
        "/etc/securebooking с переменными окружения securebooking.env (параметры "
        "подключения к БД и KMS/Vault) и файлом службы systemd securebooking.service.")
    add_body(doc,
        "Исполняемый архив приложения securebooking.jar содержит два ключевых "
        "каталога: BOOT-INF/classes (конфигурация application.yml, шаблон интерфейса "
        "booking.html, SQL-миграция db/migration/V1__init.sql и скомпилированные "
        "классы пакетов web/*.class и booking/*.class) и BOOT-INF/lib (библиотеки "
        "spring-web-mvc.jar, vault-kms-crypto.jar, flyway-core.jar и связка драйвера "
        "postgresql + logback.jar). Отношения «manifest» связывают физические "
        "артефакты с компонентами BookingWebLayer, BookingCoreService и "
        "AuditLogService. Соответствие сведено в таблицу 2.4.")

    dep_rows = [
        ("securebooking-host-config.tar.gz\n(/etc/nginx, /etc/securebooking)", "securebooking.conf, ssl/fullchain.pem, securebooking.env, securebooking.service", "BookingWebLayer – завершение HTTPS/TLS, параметры среды и запуск systemd"),
        ("securebooking.jar\n(BOOT-INF/classes)", "application.yml, booking.html, web/*.class", "BookingWebLayer – веб-контроллер, интерфейс расписания и обработка ошибок"),
        ("securebooking.jar\n(BOOT-INF/classes)", "booking/*.class, db/migration/V1__init.sql", "BookingCoreService – логика проверок BR-01–BR-05, автомат Booking и схема БД"),
        ("securebooking.jar\n(BOOT-INF/lib)", "spring-web-mvc.jar, vault-kms-crypto.jar, flyway-core.jar", "BookingCoreService – веб-фреймворк, клиент шифрования KMS/Vault и миграции"),
        ("securebooking.jar\n(BOOT-INF/lib)", "postgresql + logback.jar", "AuditLogService – доступ к PostgreSQL 16 и ротация системного журнала Logback"),
    ]
    add_table(doc,
        "Таблица 2.4 – Артефакты развёртывания и манифестируемые компоненты",
        ["Пакет / каталог", "Артефакты", "Манифестируемый компонент и роль"],
        dep_rows,
        [5.0, 5.2, 6.3],
        font_size=10)

    # --- 2.5 ---
    add_subsection_heading(doc, "2.5 Обновление описания дизайна и записей решений")
    add_body(doc,
        "Описание дизайна docs/sdd.md обновлено с версии 1.1 до версии 1.2. В "
        "историю изменений внесена запись о добавлении статических диаграмм UML и "
        "реализации подсистемы бронирования, добавлена сводная таблица трассируемости "
        "между поведенческими (ЛР № 5) и статическими (ЛР № 6) представлениями, а "
        "также ссылки на новую запись решения ADR-0007. Три новые диаграммы "
        "оформлены как проектные представления 013-class-booking – "
        "015-deployment-booking, перечисленные в таблице 2.5.")

    sdd_rows = [
        ("013-class-booking", "Классы: подсистема бронирования переговорных", "Logical / Class Structure"),
        ("014-component-booking", "Компоненты: бронирование в системе SecureBooking", "Component Structure"),
        ("015-deployment-booking", "Развёртывание: артефакты и манифестация бронирования", "Deployment / Physical Packaging"),
    ]
    add_table(doc,
        "Таблица 2.5 – Новые проектные представления в описании дизайна SDD v1.2",
        ["ID представления", "Диаграмма", "Точка зрения"],
        sdd_rows,
        [4.2, 7.2, 5.1],
        font_size=10.5)

    add_body(doc,
        "Механизмы построения статических диаграмм в среде draw.io, правила "
        "графического оформления, цветовое разделение библиотечных и прикладных "
        "классов, а также сквозная трассировка между моделями ЛР № 5, классами, "
        "компонентами, артефактами и исходным кодом описаны в новой записи "
        "архитектурного решения ADR-0007 (docs/adr/0007-uml-static-models-drawio.md). "
        "Кроме того, дополнен раздел «Дополнительная информация» ранее принятой "
        "записи ADR-0006: указаны конкретные классы (BookingController, "
        "BookingService, VaultCryptoService, AuditLogService, Booking), компоненты и "
        "физические артефакты (securebooking.jar), реализующие транзакционную "
        "проверку конфликтов, шифрование ПДн и конечный автомат.")

    # --- 2.6 ---
    add_subsection_heading(doc, "2.6 Разработка основного функционала")
    add_body(doc,
        "В соответствии с согласованным планом реализации v3 во второй итерации "
        "выполнена программная реализация и модульное тестирование подсистемы "
        "бронирования переговорных комнат, непосредственно соответствующей "
        "разработанным диаграммам классов, компонентов и развёртывания. Отметки о "
        "выполнении задач и трассируемость сведены в файл docs/plan/progress.md. "
        "Выполненные задачи приведены в таблице 2.6.")

    dev_rows = [
        ("1", "Сущность Booking с пятисостоятельным автоматом и валидатор SlotValidator (BR-01, BR-04)", "BR-01, BR-04, BR-05, UC-07"),
        ("2", "Репозиторий BookingRepository с подсчётом лимита и транзакционной проверкой пересечений", "BR-02, BR-03, UC-03"),
        ("3", "Интерфейс CryptoService и адаптер VaultCryptoService (AES-256-GCM) с откатом при сбое", "NFR-01, NFR-04, UC-04"),
        ("4", "Контроллер BookingController и BookingExceptionHandler (ответ 409 Conflict с альтернативами)", "BR-03, NFR-05,\nUC-02, UC-06"),
        ("5", "Служба аудита AuditLogService, миграция V1__init.sql и модульные/веб-тесты подсистемы", "NFR-02, NFR-03, NFR-06, UC-05"),
    ]
    add_table(doc,
        "Таблица 2.6 – Выполненные задачи второй итерации реализации",
        ["№", "Задача", "Требование"],
        dev_rows,
        [1.1, 10.6, 4.8],
        [WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER],
        font_size=10.5)

    add_body(doc,
        "Все классы реализованы в соответствии со спроектированными интерфейсами и "
        "покрыты модульными и веб-тестами (BookingServiceTest, SlotValidatorTest, "
        "VaultCryptoServiceTest, BookingControllerWebTest), подтверждающими "
        "соблюдение бизнес-правил BR-01 – BR-05 и откат транзакции при сбое KMS.")

    # --- 2.7 ---
    add_subsection_heading(doc, "2.7 Фиксация изменений в ветке lab6")
    add_body(doc,
        "Подготовленные статические диаграммы, обновлённое описание дизайна v1.2, "
        "записи архитектурных решений ADR-0007 и ADR-0006, журнал хода реализации "
        "docs/plan/progress.md и исходный код подсистемы бронирования с тестами "
        "зафиксированы тремя тематическими коммитами в ветке lab6 и подготовлены к "
        "отправке в удалённый репозиторий loveexw/SDLC с оформлением запроса на "
        "слияние в основную ветвь main. Использованные команды Git перечислены в "
        "таблице 2.7, а последовательность коммитов – в листинге 2.1.")

    git_rows = [
        ("git switch -c lab6", "Создание ветки lab6 от актуальной основной ветви main"),
        ("git status", "Проверка изменённых и новых файлов в рабочей копии"),
        ("git diff docs/adr/0006-uml-dynamic-behavior.md", "Проверка дополнений в записи архитектурного решения ADR-0006"),
        ("git add docs/uml / docs/sdd.md docs/adr docs/plan / src", "Поэтапное добавление диаграмм, документации и кода в индекс"),
        ("git commit -m \"...\"", "Фиксация трёх тематических коммитов в ветке lab6"),
        ("git push -u origin lab6", "Отправка ветки lab6 в удалённый репозиторий GitHub"),
        ("git log --oneline --graph -10", "Просмотр графа истории коммитов репозитория"),
    ]
    add_table(doc,
        "Таблица 2.7 – Команды Git, использованные в работе",
        ["Команда", "Назначение"],
        git_rows,
        [7.4, 9.1],
        font_size=10.5)

    git_listing = (
        "$ git switch main && git pull\n"
        "$ git switch -c lab6\n"
        "$ git add docs/uml/\n"
        "$ git commit -m \"lab6: статические диаграммы UML подсистемы бронирования (классы, компоненты, развёртывание)\"\n"
        "$ git add docs/sdd.md docs/adr/ docs/plan/progress.md\n"
        "$ git commit -m \"lab6: SDD v1.2 (013-015), ADR-0007, дополнение ADR-0006 и ход плана\"\n"
        "$ git add src/\n"
        "$ git commit -m \"lab6: итерация 2 — подсистема бронирования, VaultCryptoService, аудит и тесты\"\n"
        "$ git push -u origin lab6"
    )
    add_code_box(doc, "Листинг 2.1 – Фиксация тематических коммитов в ветке lab6", git_listing, font_size=9.0)

    # =========================================================================
    # РАЗДЕЛ 3: АНАЛИЗ ИЗМЕНЕНИЙ В РЕПОЗИТОРИИ
    # =========================================================================
    add_section_heading(doc, "3 АНАЛИЗ ИЗМЕНЕНИЙ В РЕПОЗИТОРИИ",
                        toc_title="3 Анализ изменений в репозитории", new_page=True)

    add_body(doc,
        "В результате выполнения лабораторной работы № 6 в каталог docs/uml "
        "репозитория https://github.com/loveexw/SDLC добавлены три статические "
        "диаграммы UML подсистемы бронирования в форматах drawio, PDF и PNG, "
        "создана запись архитектурного решения ADR-0007, обновлено описание дизайна "
        "до версии 1.2, дополнена запись ADR-0006, добавлен журнал хода реализации "
        "docs/plan/progress.md, а в каталог src добавлена реализация подсистемы "
        "бронирования с модульными и веб-тестами. Перечень изменений представлен в "
        "таблице 3.1.")

    repo_rows = [
        ("docs/uml/Приложение_А_Диаграмма_классов.\n{drawio,pdf,png}", "Диаграмма классов подсистемы бронирования (013-class-booking)"),
        ("docs/uml/Приложение_Б_Диаграмма_компонентов.\n{drawio,pdf,png}", "Диаграмма компонентов подсистемы бронирования (014-component-booking)"),
        ("docs/uml/Приложение_В_Диаграмма_развертывания.\n{drawio,pdf,png}", "Диаграмма развёртывания и манифестации (015-deployment-booking)"),
        ("docs/uml/README.md", "Актуализация реестра UML-моделей каталога"),
        ("docs/sdd.md", "Обновление до версии 1.2: представления 013–015, ссылка на ADR-0007 и таблица трассируемости"),
        ("docs/adr/0007-uml-static-models-drawio.md", "Новая запись решения о статических моделях UML и связях"),
        ("docs/adr/0006-uml-dynamic-behavior.md", "Дополнение связей динамических моделей со статическими представлениями 013–015"),
        ("docs/plan/progress.md", "Фиксация хода итераций 1–2 плана v3 и трассировки задач к классам"),
        ("src/main/.../{web,booking,crypto,audit}", "Реализация BookingController, BookingService, SlotValidator, VaultCryptoService, AuditLogService и Booking"),
        ("src/test/.../{web,booking,crypto}", "Модульные и веб-тесты подсистемы бронирования и шифрования ПДн"),
    ]
    add_table(doc,
        "Таблица 3.1 – Изменения ветки lab6",
        ["Файл или каталог", "Изменение"],
        repo_rows,
        [8.4, 8.1],
        font_size=10)

    add_body(doc,
        "Каждая лабораторная работа оформлена отдельной веткой (lab5, lab6) от "
        "стабильного состояния основной ветви main, что обеспечивает прозрачность "
        "истории и удобство проверки через запрос на слияние.")
    add_body(doc,
        "Таким образом, все пункты задания лабораторной работы № 6 выполнены в "
        "полном объёме: статические диаграммы подсистемы бронирования согласованы с "
        "кодовой базой и поведенческими моделями лабораторной работы № 5, "
        "документация SDD и ADR актуализирована, а результаты подготовлены к "
        "фиксации в репозитории Git.")

    # =========================================================================
    # ЗАКЛЮЧЕНИЕ
    # =========================================================================
    add_struct_heading(doc, "ЗАКЛЮЧЕНИЕ", toc_title="Заключение", new_page=True)

    add_body(doc,
        "В ходе выполнения лабораторной работы № 6 изучены теоретические основы и "
        "практические приёмы моделирования статической структуры программного "
        "обеспечения на языке UML с помощью диаграмм классов, компонентов и "
        "развёртывания.")
    add_body(doc,
        "Для подсистемы «Бронирование переговорных комнат» системы SecureBooking "
        "разработаны три взаимосвязанные структурные диаграммы в среде draw.io, "
        "согласованные с поведенческими моделями лабораторной работы № 5 и кодовой "
        "базой проекта. Все схемы сохранены в форматах drawio, PDF и PNG с "
        "соответствующими именами и вынесены в приложения А – В.")
    add_body(doc,
        "Диаграмма классов отражает двенадцать прикладных и библиотечных классов "
        "и интерфейсов подсистемы бронирования, включая обобщение, реализацию "
        "интерфейса CryptoService, агрегацию сервисов с именами ролей и зависимости "
        "использования. Диаграмма компонентов фиксирует десять программных "
        "компонентов в рамке UML «Бронирование в системе SecureBooking» с портами, "
        "шестью соединителями сборки «шар – гнездо» и четырьмя штриховыми "
        "зависимостями от сертификатов TLS, конфигурации, криптосервиса KMS/Vault "
        "и службы аудита. Диаграмма развёртывания показывает физическую упаковку "
        "комплекта конфигурации securebooking-host-config.tar.gz и исполняемого "
        "архива securebooking.jar (BOOT-INF/classes и BOOT-INF/lib) и манифестацию "
        "исполняемых компонентов.")
    add_body(doc,
        "Документация проекта обновлена: описание дизайна доведено до версии 1.2 "
        "(представления 013-class-booking – 015-deployment-booking), механизмы "
        "построения и сквозные связи с требованиями и решениями зафиксированы в "
        "новой записи ADR-0007 и дополнении к ADR-0006. В рамках второй итерации "
        "плана v3 реализованы и протестированы модули бронирования, валидации, "
        "шифрования ПДн и аудита.")
    add_body(doc,
        "Практическая значимость выполненной работы заключается в обеспечении "
        "полной трассируемости между требованиями SRS, поведенческими моделями "
        "бронирования ЛР № 5, статической объектной архитектурой кода и физическими "
        "артефактами поставки системы SecureBooking.")

    # =========================================================================
    # СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ
    # =========================================================================
    add_struct_heading(doc, "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ",
                       toc_title="Список использованных источников", new_page=True)

    refs = [
        "[1] Буч, Г. Язык UML. Руководство пользователя / Г. Буч [и др.] ; пер. с англ. – 2-е изд. – М. : ДМК Пресс, 2006. – 496 с.",
        "[2] Unified Modeling Language. Version 2.5.1 [Электронный ресурс] / Object Management Group. – Режим доступа : https://www.omg.org/spec/UML/2.5.1/.",
        "[3] Ларман, К. Применение UML 2.0 и шаблонов проектирования / К. Ларман ; пер. с англ. – 3-е изд. – М. : Вильямс, 2013. – 736 с.",
        "[4] Моделирование статической структуры системы на языке UML [Электронный ресурс] : задание к лаб. работе № 6 по дисц. «Жизненный цикл разработки программного обеспечения». – Минск : БГУИР, 2026.",
    ]
    for ref in refs:
        add_body(doc, ref, space_after=4)

    # =========================================================================
    # ПРИЛОЖЕНИЯ А – В (строго 3 обязательных приложения, как в примере ЛР6!)
    # =========================================================================
    add_appendix_diagram(doc, "А", "Диаграмма классов",
                         os.path.join(DIAG_DIR, "Приложение_А_Диаграмма_классов.png"), width_cm=16.5)

    add_appendix_diagram(doc, "Б", "Диаграмма компонентов",
                         os.path.join(DIAG_DIR, "Приложение_Б_Диаграмма_компонентов.png"), width_cm=16.5)

    add_appendix_diagram(doc, "В", "Диаграмма развёртывания",
                         os.path.join(DIAG_DIR, "Приложение_В_Диаграмма_развертывания.png"), width_cm=16.5)

    doc.save(OUT_DOCX)
    print(f"Report saved successfully: {OUT_DOCX}")


if __name__ == "__main__":
    build_report()
