from pydantic import BaseModel


class Chunk(BaseModel):
    section: str
    text: str


class ParsedResume(BaseModel):
    resume_id: str
    characters: int
    chunks: list[Chunk]
