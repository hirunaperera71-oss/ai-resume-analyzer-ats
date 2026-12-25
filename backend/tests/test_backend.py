import io

from docx import Document
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.analysis import Match
from app.services import gemini
from app.services.chunker import chunk_resume
from app.services.scoring import score

client = TestClient(app)


def test_chunker_detects_sections():
    chunks = chunk_resume("Jane Doe\nSkills:\nPython\nExperience\n" + "x" * 2000)
    assert [c["section"] for c in chunks][:3] == ["header", "skills", "experience"]
    assert all(len(c["text"]) <= 800 for c in chunks)


def test_upload_docx(monkeypatch):
    monkeypatch.setattr(gemini, "embed", lambda texts: [[1.0, 0.0] for _ in texts])
    doc, buf = Document(), io.BytesIO()
    doc.add_paragraph("Skills")
    doc.add_paragraph("Python, FastAPI")
    doc.save(buf)
    res = client.post("/api/resumes", files={"file": ("cv.docx", buf.getvalue())})
    assert res.status_code == 201
    assert res.json()["chunks"][0]["section"] == "skills"


def test_rejects_wrong_type():
    res = client.post("/api/resumes", files={"file": ("cv.txt", b"hello")})
    assert res.status_code == 422


def test_score_weights_must_haves():
    matches = [
        Match(name="Python", importance="must", status="met", evidence=""),
        Match(name="AWS", importance="nice", status="missing", evidence=""),
    ]
    assert score(matches) == 67
    assert score([]) == 0
