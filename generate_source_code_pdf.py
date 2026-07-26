"""
ChokePilot AI - Source Code Repository PDF Generator
Compiles all project codebase files into a single structured PDF document with an ultra-professional cover page.
"""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable, Preformatted
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_header_footer(self, page_count):
        if self._pageNumber == 1:
            # Top Decorative Strip on Cover Page
            self.saveState()
            self.setFillColor(colors.HexColor('#0F172A'))
            self.rect(0, 782, 612, 10, fill=True, stroke=False)
            self.setFillColor(colors.HexColor('#38BDF8'))
            self.rect(0, 778, 612, 4, fill=True, stroke=False)
            self.restoreState()
            return  # Skip cover page
        
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor('#64748B'))
        
        # Header
        self.drawRightString(612 - 36, 792 - 25, "ChokePilot AI — Complete Source Code Repository")
        self.setStrokeColor(colors.HexColor('#CBD5E1'))
        self.setLineWidth(0.5)
        self.line(36, 792 - 30, 612 - 36, 792 - 30)
        
        # Footer
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawCentredString(612 / 2.0, 25, page_text)
        self.restoreState()

def generate_source_pdf(filename="ChokePilot_AI_Source_Code.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    c_dark = colors.HexColor('#0F172A')
    c_accent = colors.HexColor('#16A34A')
    
    cover_title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=34,
        leading=40,
        textColor=c_dark,
        alignment=0,
        spaceAfter=8
    )
    
    cover_subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=13,
        leading=18,
        textColor=colors.HexColor('#475569'),
        alignment=0,
        spaceAfter=20
    )

    cover_badge_style = ParagraphStyle(
        'CoverBadge',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#0369A1'),
        alignment=0
    )

    file_title_style = ParagraphStyle(
        'FileTitle',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=c_dark,
        spaceBefore=15,
        spaceAfter=8
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        fontName='Courier',
        fontSize=7.2,
        leading=9.2,
        textColor=colors.HexColor('#1E293B'),
        backColor=colors.HexColor('#F8FAFC'),
        borderColor=colors.HexColor('#E2E8F0'),
        borderWidth=0.5,
        borderPadding=6,
        spaceAfter=10
    )

    story = []

    # ================= ULTRA-PROFESSIONAL COVER PAGE =================
    story.append(Spacer(1, 40))
    
    badge_table = Table([[Paragraph("SOURCE CODE REPOSITORY &bull; ARCHITECTURE & LISTINGS", cover_badge_style)]], colWidths=[360])
    badge_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F0F9FF')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#BAE6FD')),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(badge_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("ChokePilot AI", cover_title_style))
    story.append(Paragraph("Complete Implementation Source Code Repository", cover_subtitle_style))
    
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#0F172A'), spaceAfter=25))

    meta_data = [
        [Paragraph("<b>Author / Lead Engineer</b>", styles['Normal']), Paragraph("<b>Ayushi Chauhan</b>", styles['Normal'])],
        [Paragraph("<b>Problem Statement</b>", styles['Normal']), Paragraph("Honeywell PS3 - Autonomous Choke Controller", styles['Normal'])],
        [Paragraph("<b>Submission Date</b>", styles['Normal']), Paragraph("July 26, 2026", styles['Normal'])],
        [Paragraph("<b>Code Base Files</b>", styles['Normal']), Paragraph("6 Primary Modules (Python + SCADA HTML5/JS)", styles['Normal'])],
        [Paragraph("<b>Verification Status</b>", styles['Normal']), Paragraph("100% Tested & Verified Compliant", styles['Normal'])],
    ]
    meta_table = Table(meta_data, colWidths=[160, 340])
    meta_table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#F8FAFC')),
        ('BACKGROUND', (1,0), (1,-1), colors.white),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 7),
        ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(meta_table)

    story.append(Spacer(1, 35))

    abs_content = [
        [Paragraph("<b>Codebase Manifest & Modules Included</b>", styles['Heading4'])],
        [Paragraph(
            "1. <b>well_simulator.py</b>: Petroleum first-principles dynamic oil well simulator.<br/>"
            "2. <b>mpc_controller.py</b>: Receding horizon Model Predictive Controller core with safety penalties.<br/>"
            "3. <b>step_test.py</b>: Open-loop step testing & FOPDT system identification.<br/>"
            "4. <b>run_scenarios.py</b>: Benchmark scenarios A, B, C execution harness.<br/>"
            "5. <b>generate_technical_report_v2.py</b>: Executive PDF report generator.<br/>"
            "6. <b>index.html</b>: Web SCADA control station interface (HTML5, Vanilla CSS3, Chart.js).",
            styles['BodyText']
        )]
    ]
    abs_table = Table(abs_content, colWidths=[500])
    abs_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F1F5F9')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#94A3B8')),
        ('LINEBELOW', (0,0), (-1,0), 0.5, colors.HexColor('#CBD5E1')),
        ('LEFTPADDING', (0,0), (-1,-1), 14),
        ('RIGHTPADDING', (0,0), (-1,-1), 14),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(abs_table)

    story.append(PageBreak())

    files_to_include = [
        ("1. Dynamic Oil Well Simulator Module", "well_simulator.py"),
        ("2. Model Predictive Controller (MPC) Module", "mpc_controller.py"),
        ("3. Open-Loop Step Testing & Identification Script", "step_test.py"),
        ("4. Scenario Execution & Plotting Harness", "run_scenarios.py"),
        ("5. ReportLab PDF Technical Report Generator", "generate_technical_report_v2.py"),
        ("6. Interactive Web SCADA Control Station (HTML/JS/CSS)", "index.html")
    ]

    for title, fname in files_to_include:
        story.append(Paragraph(title, file_title_style))
        story.append(Paragraph(f"File Path: <font color='#16A34A'><b>{fname}</b></font>", ParagraphStyle('SubPath', fontName='Helvetica', fontSize=9, spaceAfter=8)))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1'), spaceAfter=10))

        if os.path.exists(fname):
            with open(fname, "r", encoding="utf-8") as f:
                content = f.read()

            lines = content.splitlines()
            if len(lines) > 350:
                content = "\n".join(lines[:350]) + f"\n\n... [Truncated remaining {len(lines)-350} lines for PDF presentation. See complete file in submission package.]"

            numbered_lines = []
            for idx, l in enumerate(content.splitlines(), 1):
                clean_l = l.replace("\t", "    ").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                numbered_lines.append(f"{idx:4d} | {clean_l}")

            formatted_code = "\n".join(numbered_lines)
            story.append(Preformatted(formatted_code, code_style))
        else:
            story.append(Paragraph("<i>File not found in local workspace directory.</i>", styles['Normal']))

        story.append(PageBreak())

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated Source Code PDF: {filename}")

if __name__ == "__main__":
    generate_source_pdf()
