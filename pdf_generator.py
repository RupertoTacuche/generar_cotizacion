import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generar_pdf_cotizacion(folio, cliente, telefono, items, total):
    """Construye y devuelve un buffer binario en memoria con el PDF formateado."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    story = []
    styles = getSampleStyleSheet()

    # Estilos del encabezado
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1E3A8A')
    )
    subtitle_style = ParagraphStyle(
        'SubTitleStyle',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#4B5563')
    )

    # Título y Datos Generales
    story.append(Paragraph(f"<b>COTIZACIÓN {folio}</b>", title_style))
    story.append(Paragraph(f"<b>Cliente:</b> {cliente} | <b>Teléfono:</b> {telefono if telefono else 'N/A'}", subtitle_style))
    story.append(Spacer(1, 15))

    # Encabezados de la tabla
    data = [["Descripción", "Cant.", "P. Unitario", "Importe"]]
    
    # Filas de partidas
    for item in items:
        importe = item['cantidad'] * item['precio']
        data.append([
            item['descripcion'],
            str(item['cantidad']),
            f"${item['precio']:,.2f}",
            f"${importe:,.2f}"
        ])
    
    # Fila del Total
    data.append(["", "", "TOTAL:", f"${total:,.2f}"])

    # Creación y formato de la tabla
    tabla = Table(data, colWidths=[240, 60, 110, 110])
    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E3A8A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('GRID', (0, 0), (-1, -2), 0.5, colors.HexColor('#E5E7EB')),
        ('BACKGROUND', (0, 1), (-1, -2), colors.HexColor('#F9FAFB')),
        ('FONTNAME', (-2, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (-2, -1), (-1, -1), 11),
        ('TEXTCOLOR', (-2, -1), (-1, -1), colors.HexColor('#1E3A8A')),
        ('TOPPADDING', (-2, -1), (-1, -1), 10),
    ]))
    
    story.append(tabla)
    story.append(Spacer(1, 20))
    story.append(Paragraph("<i>Gracias por su preferencia. Esta cotización tiene una vigencia de 15 días.</i>", subtitle_style))

    # Construir PDF
    doc.build(story)
    buffer.seek(0)
    return buffer