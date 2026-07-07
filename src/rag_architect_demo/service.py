from __future__ import annotations

from .chunking import SentenceChunker
from .llm import LLMClient
from .models import Answer, Document
from .vectorstore import VectorStore


class RAGService:
    def __init__(self, vector_store: VectorStore, llm: LLMClient, chunker: SentenceChunker | None = None) -> None:
        self.vector_store = vector_store
        self.llm = llm
        self.chunker = chunker or SentenceChunker()

    def ingest(self, document: Document) -> int:
        chunks = self.chunker.split(document)
        self.vector_store.upsert(chunks)
        return len(chunks)

    def query(self, question: str, limit: int = 4) -> Answer:
        retrieved = self.vector_store.search(question, limit=limit)
        response = self.llm.answer(question, retrieved)
        citations = [item.chunk.chunk_id for item in retrieved]
        return Answer(question=question, answer=response, citations=citations)
