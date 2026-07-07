from __future__ import annotations

from typing import Protocol

from .models import RetrievedChunk


class LLMClient(Protocol):
    def answer(self, question: str, context: list[RetrievedChunk]) -> str:
        ...


class FakeLLMClient:
    """Deterministic generator for tests and architecture review."""

    def answer(self, question: str, context: list[RetrievedChunk]) -> str:
        if not context:
            return "I do not have enough retrieved context to answer that question."

        best = context[0].chunk.text.strip()
        return f"Based on the retrieved context, {best}"
