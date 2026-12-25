from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from google.genai import errors

from app.core.config import CORS_ORIGINS
from app.routers import resumes

app = FastAPI(title="AI Resume Analyzer")
app.add_middleware(
    CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"]
)
app.include_router(resumes.router)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.exception_handler(errors.APIError)
def gemini_error(_: Request, exc: errors.APIError):
    busy = exc.code == 429
    message = "AI rate limit reached. Try again shortly." if busy else "The AI service failed."
    return JSONResponse({"detail": message}, status_code=429 if busy else 502)
