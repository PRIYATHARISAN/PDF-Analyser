"""API route definitions."""

from fastapi import APIRouter, HTTPException, UploadFile

from app import models, services
from app.schemas import AnswerResponse, HealthResponse, QuestionRequest, UploadResponse

router = APIRouter(prefix="/api")


@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    result = services.process_pdf(file.file)

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    return UploadResponse(
        status="success",
        message=f"PDF processed successfully. {result['chunks']} text chunks from {result['pages']} pages.",
        pages=result["pages"],
        chunks=result["chunks"],
    )


@router.post("/ask", response_model=AnswerResponse)
async def ask_question(req: QuestionRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        result = services.answer_question(question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    return AnswerResponse(answer=result["answer"], sources=result["sources"])


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="ok", models_loaded=models.is_configured())
