# AI-Powered Resume Analyzer & ATS Checker
RAG app: FastAPI, ChromaDB, Gemini, React.

## Status
- [x] Architecture
- [x] Backend foundation: upload, parsing, chunking, vector store
- [x] Gemini RAG pipeline
- [x] React frontend
- [x] CI and deployment

## Run the backend (Python 3.11+)
    cd backend
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env
    uvicorn app.main:app --reload

API docs: http://localhost:8000/docs
Tests: `pytest`

Add your `GEMINI_API_KEY` to `backend/.env` before uploading a resume.

## Run the frontend (Node 22)
    cd frontend
    npm install
    npm run dev

## Docker
Create `backend/.env`, then run `docker compose up --build`.

## How it works
Upload → parse → section chunks → Gemini embeddings → ChromaDB.
Analysis extracts job requirements, retrieves evidence for each, and has Gemini assess them
against the full resume. The score is computed in code (must-have = 2, nice-to-have = 1).

## Deploy
**Render (backend):** new Web Service, root directory `backend`, runtime Docker. Set
`GEMINI_API_KEY` and `CORS_ORIGINS` (your Vercel URL, no trailing slash). For persistence,
attach a disk at `/data` and set `CHROMA_PATH=/data/chroma`.

**Vercel (frontend):** import the repo, root directory `frontend`, preset Vite. Set
`VITE_API_URL` to the Render URL and deploy.

## Limitations
No authentication or rate limiting: add both before sharing a public link, or others can
use up your API quota. Stored resumes are not expired automatically. Scanned PDFs are not supported.
The score is a guide, not the result of any real ATS.
