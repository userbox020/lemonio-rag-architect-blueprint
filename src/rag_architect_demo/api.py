from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .llm import FakeLLMClient
from .models import Document
from .service import RAGService
from .vectorstore import MemoryVectorStore

app = FastAPI(title="RAG Architect Demo", version="0.1.0")
service = RAGService(vector_store=MemoryVectorStore(), llm=FakeLLMClient())


class IngestRequest(BaseModel):
    document_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    metadata: dict[str, str] = Field(default_factory=dict)


class IngestResponse(BaseModel):
    document_id: str
    chunks_indexed: int


class QueryRequest(BaseModel):
    question: str = Field(min_length=1)
    limit: int = Field(default=4, ge=1, le=10)


class QueryResponse(BaseModel):
    answer: str
    citations: list[str]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/documents", response_model=IngestResponse)
def ingest_document(request: IngestRequest) -> IngestResponse:
    document = Document(document_id=request.document_id, text=request.text, metadata=request.metadata)
    chunks_indexed = service.ingest(document)
    return IngestResponse(document_id=request.document_id, chunks_indexed=chunks_indexed)


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    answer = service.query(request.question, limit=request.limit)
    return QueryResponse(answer=answer.answer, citations=answer.citations)
