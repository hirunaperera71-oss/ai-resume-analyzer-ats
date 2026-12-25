"""Extract plain text from PDF and DOCX uploads."""
import io
import zipfile

import pdfplumber
from docx import Document

MAX_PAGES = 10
MAX_DOCX_UNZIPPED = 30 * 1024 * 1024  # guards against zip bombs


class ParseError(ValueError):
    """A problem the user can fix; the message is safe to show."""


def _pdf(data: bytes) -> str:
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        if len(pdf.pages) > MAX_PAGES:
            raise ParseError(f"Resume is longer than {MAX_PAGES} pages.")
        return "\n".join(page.extract_text() or "" for page in pdf.pages)


def _docx(data: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(i.file_size for i in archive.infolist()) > MAX_DOCX_UNZIPPED:
            raise ParseError("DOCX content is too large.")
    doc = Document(io.BytesIO(data))
    lines = [p.text for p in doc.paragraphs]
    # Many resume templates keep content in tables.
    for table in doc.tables:
        for row in table.rows:
            lines.extend(dict.fromkeys(cell.text for cell in row.cells))
    return "\n".join(lines)


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf") and data.startswith(b"%PDF"):
        reader = _pdf
    elif name.endswith(".docx") and data.startswith(b"PK"):
        reader = _docx
    else:
        raise ParseError("Upload a valid PDF or DOCX file.")
    try:
        text = reader(data).strip()
    except ParseError:
        raise
    except Exception as exc:
        raise ParseError("The file is corrupted or password-protected.") from exc
    if not text:
        raise ParseError("No text found. Scanned resumes are not supported yet.")
    return text
