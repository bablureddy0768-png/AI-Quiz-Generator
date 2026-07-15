from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from quiz_ai import generate_quiz, generate_quiz_from_text, extract_text_from_pdf
from generate_pdf import generate_pdf_report

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "AI Quiz Generator Running"}

@app.get("/generate-quiz")
def quiz(topic: str, difficulty: str, num_questions: int = 5):
    topic = topic.strip()
    if len(topic) < 2:
        raise HTTPException(status_code=400, detail="Topic must be at least 2 characters.")
    if len(topic) > 200:
        raise HTTPException(status_code=400, detail="Topic must be under 200 characters.")
    if num_questions not in [3, 5, 8, 10]:
        num_questions = 5
    return generate_quiz(topic, difficulty, num_questions)

@app.post("/generate-quiz-from-pdf")
async def quiz_from_pdf(
    file: UploadFile = File(...),
    difficulty: str = Form("medium"),
    num_questions: int = Form(5)
):
    try:
        if num_questions not in [3, 5, 8, 10]:
            num_questions = 5
        pdf_bytes = await file.read()
        pdf_text = extract_text_from_pdf(pdf_bytes)

        if not pdf_text or len(pdf_text.strip()) < 50:
            raise HTTPException(status_code=400, detail="Could not extract enough text from PDF. Make sure it's a text-based PDF, not a scanned image.")

        quiz_data = generate_quiz_from_text(pdf_text, difficulty, num_questions)
        return quiz_data

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ PDF quiz error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/export-pdf")
async def export_pdf(request: Request):
    try:
        data = await request.json()
        pdf_bytes = generate_pdf_report(data)
        topic = data.get('topic', 'quiz').replace(' ', '-')[:40]
        filename = f"quiz-results-{topic}.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )
    except Exception as e:
        print(f"❌ PDF export error: {e}")
        raise HTTPException(status_code=500, detail=str(e))