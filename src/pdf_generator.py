# src/pdf_generator.py
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
import os
import re


def _clean_ai_text_no_markdown(text: str) -> str:
    """
    Clean AI text:
    - remove ** markers
    - remove bullet prefixes (*, -, •)
    - keep each point on its own line
    """
    if not text:
        return ""

    text = re.sub(r"\*\*", "", text)

    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        line = re.sub(r"^(?:\*|-|•)\s+", "", line)
        lines.append(line)

    return "<br/>".join(lines)


def generate_pdf_report(output_path: str, context: dict):
    doc = SimpleDocTemplate(output_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = styles['Title']
    story.append(Paragraph(
        f"{context.get('ticker','TICKER')} - Investment Research Report",
        title_style
    ))
    story.append(Spacer(1, 14))

    # Heading styles
    h2_bold = ParagraphStyle(
        name="Heading2Bold",
        parent=styles['Heading2'],
        spaceBefore=12,
        spaceAfter=8,
        fontSize=13,
        leading=15
    )

    body_style = styles['BodyText']

    # Company Overview
    story.append(Paragraph("Company Overview", h2_bold))
    story.append(Spacer(1, 6))

    info = context.get('company_info', {})
    info_table_data = [[k, str(v)] for k, v in info.items() if v is not None]
    if info_table_data:
        table = Table(info_table_data, colWidths=[120, 360])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        story.append(table)
        story.append(Spacer(1, 14))

    # Key Metrics
    story.append(Paragraph("Key Metrics", h2_bold))
    story.append(Spacer(1, 6))

    metrics_data = [
        [k, f"{v:.4g}" if isinstance(v, (float, int)) else str(v)]
        for k, v in context.get('metrics', {}).items()
    ]
    if metrics_data:
        table = Table(metrics_data, colWidths=[120, 360])
        table.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        story.append(table)
        story.append(Spacer(1, 14))

    # Charts
    story.append(Paragraph("Charts", h2_bold))
    story.append(Spacer(1, 8))

    for chart in context.get('charts', []):
        if os.path.exists(chart):
            img = Image(chart, width=450, height=200)
            story.append(img)
            story.append(Spacer(1, 10))

    # AI Sections
    titles = {
        "executive_summary": "Executive Summary",
        "thesis": "Investment Thesis",
        "bull_case": "Bull Case",
        "bear_case": "Bear Case",
        "risks": "Key Risks",
        "recommendation": "Recommendation",
    }

    ai = context.get('ai_sections', {})
    for k in ['executive_summary', 'thesis', 'bull_case', 'bear_case', 'risks', 'recommendation']:
        text = ai.get(k)
        if text:
            # space before section
            story.append(Spacer(1, 16))

            # bold section heading
            story.append(Paragraph(titles.get(k), h2_bold))

            # space after heading
            story.append(Spacer(1, 6))

            story.append(Paragraph(_clean_ai_text_no_markdown(text), body_style))
            story.append(Spacer(1, 12))

    doc.build(story)
    return output_path
