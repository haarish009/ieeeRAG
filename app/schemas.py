from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    path: str = Field(..., description="PDF path relative to the app's working directory")
    title: str | None = None
    source: str | None = None


class IngestResponse(BaseModel):
    document_id: UUID
    filename: str
    chunk_count: int


class DocumentOut(BaseModel):
    id: UUID
    filename: str
    title: str | None
    source: str | None
    chunk_count: int
    created_at: datetime


class QueryRequest(BaseModel):
    question: str
    top_k: int = Field(default=5, ge=1, le=50)


class ChunkResult(BaseModel):
    chunk_id: UUID
    document_id: UUID
    filename: str
    content: str
    page_start: int | None
    page_end: int | None
    score: float


class QueryResponse(BaseModel):
    question: str
    results: list[ChunkResult]


class AskRequest(BaseModel):
    question: str
    top_k: int = Field(default=5, ge=1, le=50)


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[ChunkResult]
