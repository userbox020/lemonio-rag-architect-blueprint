from __future__ import annotations

import re

from .models import Chunk, Document


class SentenceChunker:
    def __init__(self, max_words: int = 90) -> None:
        self.max_words = max_words

    def split(self, document: Document) -> list[Chunk]:
        sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", document.text) if part.strip()]
        chunks: list[Chunk] = []
        current: list[str] = []

        for sentence in sentences:
            candidate = current + [sentence]
            if current and len(" ".join(candidate).split()) > self.max_words:
                chunks.append(self._chunk(document, len(chunks), " ".join(current)))
                current = [sentence]
            else:
                current = candidate

        if current:
            chunks.append(self._chunk(document, len(chunks), " ".join(current)))

        return chunks

    @staticmethod
    def _chunk(document: Document, index: int, text: str) -> Chunk:
        metadata = dict(document.metadata)
        metadata["chunk_index"] = str(index)
        return Chunk(
            chunk_id=f"{document.document_id}:{index}",
            document_id=document.document_id,
            text=text,
            metadata=metadata,
        )
