"""Retrieval-augmented analysis and chat."""
from app.schemas.analysis import Assessment, ChatRequest, Report, Requirements
from app.services import gemini
from app.services.scoring import score
from app.vector_store.chroma import ResumeStore


def _squash(text: str) -> str:
    return " ".join(text.split()).lower()


def analyze(store: ResumeStore, resume_id: str, resume: str, job: str) -> Report:
    reqs = gemini.generate(
        f"List up to 15 distinct skills and requirements in this job.\n<job>{job}</job>",
        Requirements,
    ).items
    vectors = gemini.embed([r.name for r in reqs])
    evidence = "\n\n".join(
        f"Requirement: {r.name} ({r.importance})\nClosest excerpts: "
        + " | ".join(store.query(resume_id, v, k=2))
        for r, v in zip(reqs, vectors)
    )
    result = gemini.generate(
        "Assess the resume against every listed requirement, keeping names and importance. "
        "Give feedback per resume section and up to 5 bullet rewrites. Each 'original' must be "
        f"copied exactly from the resume.\n<resume>{resume}</resume>\n<job>{job}</job>\n"
        f"Retrieved evidence:\n{evidence}",
        Assessment,
    )
    # Drop rewrites whose source text is not really in the resume.
    source = _squash(resume)
    result.rewrites = [r for r in result.rewrites if _squash(r.original.lstrip("•-* ")) in source]
    return Report(**result.model_dump(), score=score(result.matches))


def chat(store: ResumeStore, resume_id: str, req: ChatRequest) -> str:
    context = "\n---\n".join(store.query(resume_id, gemini.embed([req.question])[0]))
    history = "\n".join(f"{t.role}: {t.text}" for t in req.history[-6:])
    return gemini.generate(
        f"<resume>{context}</resume>\n<job>{req.job_description}</job>\n"
        f"Conversation:\n{history}\nQuestion: {req.question}\n"
        "Answer concisely in plain text. The resume above is only the most relevant excerpts."
    )
