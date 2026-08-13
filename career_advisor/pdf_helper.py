from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_pdf(profile: dict, ai_result: dict) -> bytes:
    buffer = BytesIO()
    # Margins: 40pt (letter width is 612pt, height is 792pt)
    # Printable width: 612 - 80 = 532pt
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#1E293B'), # Slate 800
        alignment=1 # Center
    )
    
    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#0F766E'), # Teal 700
        spaceBefore=10,
        spaceAfter=5
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155') # Slate 700
    )
    
    bold_body_style = ParagraphStyle(
        'CustomBoldBody',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    
    footer_style = ParagraphStyle(
        'CustomFooter',
        parent=styles['Italic'],
        fontName='Helvetica-Oblique',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#94A3B8'), # Slate 400
        alignment=1 # Center
    )
    
    story = []
    
    def add_separator():
        line_table = Table([['']], colWidths=[532], rowHeights=[2])
        line_table.setStyle(TableStyle([
            ('LINEBELOW', (0,0), (-1,-1), 1, colors.HexColor('#E2E8F0')), # Slate 200
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
        ]))
        story.append(Spacer(1, 6))
        story.append(line_table)
        story.append(Spacer(1, 6))
        
    # HEADER
    story.append(Paragraph("Career Path Advisor Report", title_style))
    add_separator()
    
    # STUDENT INFORMATION
    story.append(Paragraph("STUDENT INFORMATION", h1_style))
    
    data = [
        [
            Paragraph("<b>Name:</b>", body_style), Paragraph(profile.get("name", "N/A"), body_style),
            Paragraph("<b>Branch:</b>", body_style), Paragraph(profile.get("branch", "N/A"), body_style)
        ],
        [
            Paragraph("<b>CGPA:</b>", body_style), Paragraph(str(profile.get("cgpa", "N/A")), body_style),
            Paragraph("<b>Career Goal:</b>", body_style), Paragraph(profile.get("career_goal", "N/A") if profile.get("career_goal") else "N/A", body_style)
        ],
        [
            Paragraph("<b>Skills:</b>", body_style), Paragraph(profile.get("skills", "N/A"), body_style),
            Paragraph("", body_style), Paragraph("", body_style)
        ]
    ]
    # Printable width: 532. Columns: 80 + 186 + 80 + 186 = 532
    info_table = Table(data, colWidths=[80, 186, 80, 186])
    info_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('SPAN', (1,2), (3,2)), # Spans skills column across columns 1 to 3 of the 3rd row
    ]))
    story.append(info_table)
    
    add_separator()
    
    # AI SUMMARY
    story.append(Paragraph("AI SUMMARY", h1_style))
    summary_text = ai_result.get("summary", "No summary provided.")
    story.append(Paragraph(summary_text, body_style))
    
    add_separator()
    
    # TOP CAREER RECOMMENDATIONS
    story.append(Paragraph("TOP CAREER RECOMMENDATIONS", h1_style))
    top_careers = ai_result.get("top_careers", [])
    for idx, career in enumerate(top_careers):
        title = career.get("title", f"Recommendation {idx+1}")
        match_score = career.get("match_score", 0)
        reason = career.get("reason", "")
        roadmap = career.get("roadmap", [])
        
        career_header = f"<b>{idx+1}. {title} — {match_score}% Match</b>"
        story.append(Paragraph(career_header, bold_body_style))
        story.append(Spacer(1, 2))
        
        story.append(Paragraph(f"<i>Why this fits:</i> {reason}", body_style))
        story.append(Spacer(1, 4))
        
        if roadmap:
            story.append(Paragraph("<b>5-Step Roadmap:</b>", body_style))
            for step in roadmap:
                story.append(Paragraph(f"  • {step}", body_style))
        story.append(Spacer(1, 6))
        
    add_separator()
    
    # SKILL GAPS
    story.append(Paragraph("SKILL GAPS", h1_style))
    skill_gaps = ai_result.get("skill_gaps", [])
    if skill_gaps:
        for gap in skill_gaps:
            story.append(Paragraph(f"• {gap}", body_style))
    else:
        story.append(Paragraph("No major skill gaps identified.", body_style))
        
    add_separator()
    
    # RECOMMENDED COURSES
    story.append(Paragraph("RECOMMENDED COURSES", h1_style))
    courses = ai_result.get("recommended_courses", [])
    if courses:
        for course in courses:
            c_name = course.get("name", "Course Name")
            c_platform = course.get("platform", "Platform")
            c_url = course.get("url", "#")
            
            course_text = f"<b>{c_name}</b> ({c_platform}) — <font color='#0284C7'><u><a href='{c_url}'>{c_url}</a></u></font>"
            story.append(Paragraph(f"• {course_text}", body_style))
    else:
        story.append(Paragraph("No specific courses recommended.", body_style))
        
    add_separator()
    
    # FOOTER
    story.append(Paragraph("Generated by AI Career Path Advisor | CHARUSAT University", footer_style))
    
    doc.build(story)
    pdf_data = buffer.getvalue()
    buffer.close()
    return pdf_data
