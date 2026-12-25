import uuid

from fastapi import APIRouter, HTTPException, UploadFile

from app.core.config import MAX_UPLOAD_BYTES
from app.schemas.analysis import AnalysisRequest, ChatRequest, ChatResponse, Report
from app.schemas.resume import ParsedResume
from app.services import gemini, rag
from app.services.chunker import chunk_resume
from app.services.parser import ParseError, extract_text
from app.vector_store.chroma import full_text, get_store

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


# A plain "def" runs in a thread pool, so parsing does not block the event loop.
@router.post("", response_model=ParsedResume, status_code=201)
def upload_resume(file: UploadFile):
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "File is too large.")
    try:
        text = extract_text(file.filename or "", data)
    except ParseError as exc:
        raise HTTPException(422, str(exc)) from exc
    resume_id, chunks = str(uuid.uuid4()), chunk_resume(text)
    if not chunks or len(chunks) > 60:
        raise HTTPException(422, "Resume content is empty or too long.")
    get_store().add(resume_id, chunks, gemini.embed([c["text"] for c in chunks]))
    return ParsedResume(resume_id=resume_id, characters=len(text), chunks=chunks)


def _resume_or_404(resume_id: str) -> str:
    text = full_text(get_store(), resume_id)
    if not text:
        raise HTTPException(404, "Resume not found. Please upload it again.")
    return text


@router.post("/{resume_id}/analysis", response_model=Report)
def analyze(resume_id: str, req: AnalysisRequest):
    resume = _resume_or_404(resume_id)
    return rag.analyze(get_store(), resume_id, resume, req.job_description)


@router.post("/{resume_id}/chat", response_model=ChatResponse)
def chat(resume_id: str, req: ChatRequest):
    _resume_or_404(resume_id)
    return ChatResponse(answer=rag.chat(get_store(), resume_id, req))


@router.delete("/{resume_id}", status_code=204)
def delete(resume_id: str):
    get_store().delete(resume_id)
