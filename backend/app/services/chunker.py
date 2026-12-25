"""Split a resume into section-aware chunks."""
HEADINGS = {
    "summary": "summary", "profile": "summary", "objective": "summary",
    "experience": "experience", "work experience": "experience",
    "professional experience": "experience", "employment history": "experience",
    "education": "education", "skills": "skills", "technical skills": "skills",
    "projects": "projects", "certifications": "certifications",
}


def chunk_resume(text: str, max_chars: int = 800) -> list[dict]:
    chunks: list[dict] = []
    section, buffer = "header", ""

    def flush() -> None:
        nonlocal buffer
        if buffer.strip():
            chunks.append({"section": section, "text": buffer.strip()})
        buffer = ""

    for line in text.splitlines():
        heading = HEADINGS.get(line.strip().rstrip(":").lower())
        if heading:
            flush()
            section = heading
            continue
        # Hard-split very long lines so no chunk exceeds the limit.
        for start in range(0, len(line), max_chars):
            piece = line[start:start + max_chars]
            if len(buffer) + len(piece) + 1 > max_chars:
                flush()
            buffer += piece + "\n"
    flush()
    return chunks
