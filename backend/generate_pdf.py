import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT


def generate_pdf_report(data: dict) -> bytes:
    """Generate a PDF quiz results report from quiz result data."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=40, bottomMargin=40,
                            leftMargin=50, rightMargin=50)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle('RTitle', parent=styles['Title'], fontSize=22,
                                  alignment=TA_CENTER, textColor=colors.HexColor('#6366f1'), spaceAfter=4)
    subtitle_style = ParagraphStyle('RSub', parent=styles['Normal'], fontSize=11,
                                     alignment=TA_CENTER, textColor=colors.HexColor('#94a3b8'), spaceAfter=20)
    h2_style = ParagraphStyle('RH2', parent=styles['Heading2'], fontSize=14,
                               textColor=colors.HexColor('#1e293b'), spaceAfter=10, spaceBefore=16)
    body_style = ParagraphStyle('RBody', parent=styles['Normal'], fontSize=10, spaceAfter=4)
    correct_style = ParagraphStyle('RCorrect', parent=styles['Normal'], fontSize=10,
                                    textColor=colors.HexColor('#059669'), spaceAfter=4)
    wrong_style = ParagraphStyle('RWrong', parent=styles['Normal'], fontSize=10,
                                  textColor=colors.HexColor('#dc2626'), spaceAfter=4)
    explain_style = ParagraphStyle('RExplain', parent=styles['Normal'], fontSize=9,
                                    textColor=colors.HexColor('#6366f1'), spaceAfter=10, leftIndent=14)

    topic = data.get('topic', 'Quiz')
    difficulty = str(data.get('difficulty', 'medium')).capitalize()
    score_pct = data.get('score', 0)
    correct = data.get('correct', 0)
    total = data.get('total', 0)
    time_taken = data.get('time', 0)
    questions = data.get('questions', [])
    user_answers = data.get('answers', [])

    # Header
    story.append(Paragraph("AI Quiz Generator", title_style))
    story.append(Paragraph(f"Results Report \u2014 {topic}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#e2e8f0')))
    story.append(Spacer(1, 14))

    # Summary table
    time_str = f"{time_taken // 60}m {time_taken % 60}s" if time_taken else "\u2014"
    summary_data = [
        ['Topic', 'Difficulty', 'Score', 'Correct', 'Time'],
        [topic[:30], difficulty, f"{score_pct}%", f"{correct}/{total}", time_str]
    ]
    t = Table(summary_data, colWidths=[140, 80, 65, 70, 80])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6366f1')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#f8fafc')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f8fafc')]),
    ]))
    story.append(t)
    story.append(Spacer(1, 20))

    # Questions review
    story.append(Paragraph("Detailed Review", h2_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#e2e8f0')))
    story.append(Spacer(1, 8))

    for i, q in enumerate(questions):
        ua = user_answers[i] if i < len(user_answers) else None
        is_correct = ua == q.get('answer')
        is_skipped = ua in ['__skipped__', '__timeout__', None]

        story.append(Paragraph(f"<b>Q{i + 1}. {q.get('question', '')}</b>", body_style))

        if is_skipped:
            story.append(Paragraph("Your Answer: Skipped / Timeout \u23f3", body_style))
        elif is_correct:
            story.append(Paragraph(f"Your Answer: {ua}  \u2705 Correct!", correct_style))
        else:
            story.append(Paragraph(f"Your Answer: {ua}  \u274c Incorrect", wrong_style))
            story.append(Paragraph(f"Correct Answer: {q.get('answer', '')}", correct_style))

        if q.get('explanation'):
            story.append(Paragraph(f"\U0001f4a1 {q.get('explanation')}", explain_style))
        story.append(Spacer(1, 6))

    # Footer
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#e2e8f0')))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')} \u2022 AI Quiz Generator",
        subtitle_style
    ))

    doc.build(story)
    return buffer.getvalue()

def create_architecture_pdf():
    doc = SimpleDocTemplate("System_Architecture.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Custom Styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        alignment=TA_CENTER,
        spaceAfter=20,
        textColor=colors.darkblue
    )

    h1_style = ParagraphStyle(
        'CustomH1',
        parent=styles['Heading2'],
        fontSize=18,
        spaceBefore=15,
        spaceAfter=10,
        textColor=colors.darkblue
    )
    
    h2_style = ParagraphStyle(
        'CustomH2',
        parent=styles['Heading3'],
        fontSize=14,
        spaceBefore=10,
        spaceAfter=6,
        textColor=colors.black
    )

    body_style = styles['BodyText']
    body_style.spaceAfter = 8

    # Title
    story.append(Paragraph("AI Quiz Generator - System Architecture", title_style))
    story.append(Spacer(1, 12))

    # Executive Summary
    story.append(Paragraph("1. Executive Summary", h1_style))
    story.append(Paragraph("The <b>AI Quiz Generator</b> is a modern, interactive web application that leverages advanced Artificial Intelligence to generate educational quizzes dynamically. It transforms static topics or PDF documents into engaging learning experiences, utilizing gamification elements like 3D visuals, sound effects, and voice synthesis.", body_style))

    # Architecture Overview
    story.append(Paragraph("2. High-Level Architecture", h1_style))
    story.append(Paragraph("The system follows a <b>Client-Server Architecture</b> with a decoupled frontend and backend, communicating via RESTful JSON APIs.", body_style))
    
    # Diagram Placeholder (Text Description)
    story.append(Paragraph("<b>Architecture Flow:</b>", h2_style))
    story.append(Paragraph("User [Browser] <--> HTTPS [Frontend] <--> JSON API [Backend FastAPI] <--> Inference [AI Engine] & File Processing [PDF Parser]", body_style))

    # Tech Stack Table
    story.append(Paragraph("3. Technology Stack", h1_style))
    data = [
        ['Component', 'Technology', 'Description'],
        ['Frontend', 'HTML5, CSS3, JS', 'Vanilla JS for performance, Glassmorphism UI'],
        ['Visuals', 'Three.js', 'Interactive 3D particle background'],
        ['Backend', 'Python, FastAPI', 'High-performance async server'],
        ['AI Model', 'Llama 3.3 (Groq)', 'Generates questions & explanations'],
        ['Data Processing', 'PyPDF2', 'Extracts text from uploaded PDF documents'],
    ]
    table = Table(data, colWidths=[100, 120, 300])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(table)

    # Component Details
    story.append(Paragraph("4. Component Details", h1_style))
    
    story.append(Paragraph("4.1 Frontend Layer (index.html)", h2_style))
    story.append(Paragraph("• <b>State Management:</b> locally handles quiz state (currentQuestion, score).", body_style))
    story.append(Paragraph("• <b>3D Engine:</b> Three.js scene responding to mouse movement.", body_style))
    story.append(Paragraph("• <b>Audio Engine:</b> HTML5 Audio for effects and Web Speech API for tutoring.", body_style))

    story.append(Paragraph("4.2 Backend Layer (main.py, quiz_ai.py)", h2_style))
    story.append(Paragraph("• <b>API Endpoints:</b> /generate-quiz and /generate-quiz-from-pdf.", body_style))
    story.append(Paragraph("• <b>AI Logic:</b> Constructs optimized prompts and enforces strict JSON output.", body_style))
    story.append(Paragraph("• <b>Robust Fallback:</b> Uses pre-generated question banks if AI fails.", body_style))

    # Features
    story.append(Paragraph("5. Key Features & Data Flow", h1_style))
    story.append(Paragraph("• <b>Quiz Generation:</b> User Input -> Backend -> AI Prompt -> JSON Response -> Frontend Render.", body_style))
    story.append(Paragraph("• <b>Gamification:</b> Confetti explosions for high scores (>60%) and instant sound feedback.", body_style))
    story.append(Paragraph("• <b>Security:</b> Input sanitization and stateless backend design.", body_style))

    doc.build(story)
    print("✅ System_Architecture.pdf generated successfully!")

if __name__ == "__main__":
    create_architecture_pdf()
