from typing import Literal

from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    job_description: str = Field(min_length=50, max_length=15000)


class Requirement(BaseModel):
    name: str
    importance: Literal["must", "nice"]


class Requirements(BaseModel):
    items: list[Requirement]


class Match(Requirement):
    status: Literal["met", "partial", "missing"]
    evidence: str


class SectionFeedback(BaseModel):
    section: str
    feedback: str
    tips: list[str]


class Rewrite(BaseModel):
    original: str
    improved: str
    reason: str


class Assessment(BaseModel):
    summary: str
    matches: list[Match]
    sections: list[SectionFeedback]
    rewrites: list[Rewrite]


class Report(Assessment):
    score: int


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    text: str = Field(max_length=4000)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    job_description: str = Field("", max_length=15000)
    history: list[Turn] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    answer: str
