from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.export.columns import HEADERS, entry_to_row

# Relative column widths; scaled to fit the landscape page width.
COLUMN_WEIGHTS = [0.4, 1.5, 1.5, 1.3, 0.8, 1.0, 1.3, 1.2, 1.3, 1.0]


def build_pdf(entries, title, subtitle=""):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(letter),
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
        leftMargin=0.4 * inch,
        rightMargin=0.4 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = styles["Heading1"]
    subtitle_style = styles["Normal"]
    cell_style = ParagraphStyle(
        "cell", parent=styles["Normal"], fontSize=8, leading=10, wordWrap="CJK"
    )
    header_style = ParagraphStyle(
        "header", parent=cell_style, textColor=colors.white, fontName="Helvetica-Bold"
    )

    elements = [Paragraph(title, title_style)]
    if subtitle:
        elements.append(Paragraph(subtitle, subtitle_style))
    elements.append(Spacer(1, 0.2 * inch))

    header_row = [Paragraph(h, header_style) for h in HEADERS]
    data = [header_row]
    for i, entry in enumerate(entries, start=1):
        row = entry_to_row(i, entry)
        data.append([Paragraph(str(cell), cell_style) for cell in row])

    if len(entries) == 0:
        data.append([Paragraph("No entries found for the selected filters.", cell_style)] + [""] * (len(HEADERS) - 1))

    page_width = landscape(letter)[0] - 0.8 * inch
    total_weight = sum(COLUMN_WEIGHTS)
    col_widths = [page_width * w / total_weight for w in COLUMN_WEIGHTS]

    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f6f7")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    elements.append(table)

    doc.build(elements)
    buffer.seek(0)
    return buffer
