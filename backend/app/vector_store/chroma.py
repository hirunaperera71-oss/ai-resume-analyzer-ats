"""Persistent ChromaDB wrapper. Embeddings are always supplied by the caller."""
from functools import lru_cache

import chromadb
from chromadb.config import Settings

from app.core.config import CHROMA_PATH


class ResumeStore:
    def __init__(self, path: str = CHROMA_PATH):
        client = chromadb.PersistentClient(path=path, settings=Settings(anonymized_telemetry=False))
        self.collection = client.get_or_create_collection(
            "resumes", embedding_function=None, metadata={"hnsw:space": "cosine"}
        )

    def add(self, resume_id: str, chunks: list[dict], embeddings: list[list[float]]) -> None:
        self.collection.add(
            ids=[f"{resume_id}:{i}" for i in range(len(chunks))],
            documents=[c["text"] for c in chunks],
            metadatas=[{"resume_id": resume_id, "section": c["section"]} for c in chunks],
            embeddings=embeddings,
        )

    def query(self, resume_id: str, embedding: list[float], k: int = 4) -> list[str]:
        result = self.collection.query(
            query_embeddings=[embedding], n_results=k, where={"resume_id": resume_id}
        )
        return result["documents"][0]

    def delete(self, resume_id: str) -> None:
        self.collection.delete(where={"resume_id": resume_id})


@lru_cache
def get_store() -> ResumeStore:
    return ResumeStore()


def full_text(store: ResumeStore, resume_id: str) -> str:
    """Rebuild the resume from its chunks, in order. Empty if unknown."""
    found = store.collection.get(where={"resume_id": resume_id})
    rows = sorted(
        zip(found["ids"], found["metadatas"], found["documents"]),
        key=lambda r: int(r[0].rsplit(":", 1)[1]),
    )
    return "\n".join(f"[{meta['section']}]\n{doc}" for _, meta, doc in rows)
