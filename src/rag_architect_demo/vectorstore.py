from __future__ import annotations

import math
import re
from collections import Counter
from typing import Protocol

from .models import Chunk, RetrievedChunk


class VectorStore(Protocol):
    def upsert(self, chunks: list[Chunk]) -> None:
        ...

    def search(self, query: str, limit: int = 4) -> list[RetrievedChunk]:
        ...


class MemoryVectorStore:
    """Small deterministic store for tests and offline demos.

    Production adapters would keep the same interface and delegate to Weaviate,
    Pinecone, pgvector, or another vector database.
    """

    def __init__(self) -> None:
        self._chunks: dict[str, Chunk] = {}

    def upsert(self, chunks: list[Chunk]) -> None:
        for chunk in chunks:
            self._chunks[chunk.chunk_id] = chunk

    def search(self, query: str, limit: int = 4) -> list[RetrievedChunk]:
        query_vector = _term_vector(query)
        scored = [
            RetrievedChunk(chunk=chunk, score=_cosine(query_vector, _term_vector(chunk.text)))
            for chunk in self._chunks.values()
        ]
        return [item for item in sorted(scored, key=lambda item: item.score, reverse=True) if item.score > 0][:limit]


def _term_vector(text: str) -> Counter[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return Counter(token for token in tokens if len(token) > 2)


def _cosine(left: Counter[str], right: Counter[str]) -> float:
    if not left or not right:
        return 0.0

    shared = set(left) & set(right)
    numerator = sum(left[token] * right[token] for token in shared)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)
