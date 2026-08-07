from io import BytesIO

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt, RGBColor

from app.export.columns import HEADERS, entry_to_row

COLUMN_WEIGHTS = [0.4, 1.5, 1.5, 1.3, 0.8, 1.0, 1.3, 1.2, 1.3, 1.0]


def _set_cell_shading(cell, hex_color):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), hex_color)
    cell._tc.get_or_add_tcPr().append(shading)


def _repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def build_docx(entries, title, subtitle=""):
    document = Document()

    section = document.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = section.page_height, section.page_width
    section.left_margin = Inches(0.4)
    section.right_margin = Inches(0.4)
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)

    heading = document.add_heading(title, level=1)
    heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if subtitle:
        sub = document.add_paragraph(subtitle)
        sub.runs[0].font.size = Pt(10)
        sub.runs[0].font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    usable_width = section.page_width - section.left_margin - section.right_margin
    total_weight = sum(COLUMN_WEIGHTS)
    col_widths = [usable_width * w / total_weight for w in COLUMN_WEIGHTS]

    table = document.add_table(rows=1, cols=len(HEADERS))
    table.style = "Table Grid"
    table.autofit = False

    header_row = table.rows[0]
    _repeat_table_header(header_row)
    for idx, header_text in enumerate(HEADERS):
        cell = header_row.cells[idx]
        cell.width = col_widths[idx]
        cell.text = ""
        run = cell.paragraphs[0].add_run(header_text)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        _set_cell_shading(cell, "2C3E50")

    rows = entries if entries else []
    for i, entry in enumerate(rows, start=1):
        row_values = entry_to_row(i, entry)
        row_cells = table.add_row().cells
        for idx, value in enumerate(row_values):
            row_cells[idx].width = col_widths[idx]
            row_cells[idx].text = ""
            run = row_cells[idx].paragraphs[0].add_run(str(value))
            run.font.size = Pt(9)

    if not rows:
        row_cells = table.add_row().cells
        row_cells[0].text = ""
        run = row_cells[0].paragraphs[0].add_run("No entries found for the selected filters.")
        run.italic = True

    buffer = BytesIO()
    document.save(buffer)
    buffer.seek(0)
    return buffer
