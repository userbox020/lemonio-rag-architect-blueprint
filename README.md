# Lemon.io RAG Architect Blueprint

Compact Python reference architecture for a production-minded RAG service. It is built as a portfolio project for Senior AI Engineer / Architect roles where the expected stack includes Python, RAG, LangChain-style orchestration, LLMs, OpenAI, vector databases, Weaviate or Pinecone, FastAPI, Docker, and reliable remote delivery.

This repository is intentionally small and runnable without paid API keys. The default path uses an in-memory vector store and deterministic fake LLM so reviewers can run tests offline. The service boundaries are designed so hosted OpenAI, Pinecone, and Weaviate adapters can be added without changing the domain layer.

## What It Demonstrates

- Python architecture for ingestion, chunking, retrieval, and answer generation.
- RAG pipeline design with explicit service boundaries.
- Vector store abstraction with an offline in-memory implementation.
- FastAPI endpoint shape for document ingestion and question answering.
- Docker Compose notes for Weaviate-backed local deployment.
- Testability without network calls, secrets, or vendor lock-in.

## Why This Matters

RAG systems often fail because retrieval, prompting, storage, and app boundaries are mixed together. This blueprint keeps the core pipeline independent from transport, vector database, and LLM vendors. That makes it easier to swap between local tests, OpenAI, Weaviate, Pinecone, or future vLLM deployments.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev]
pytest
uvicorn rag_architect_demo.api:app --reload
```

## Example API Calls

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/documents -ContentType application/json -Body '{"document_id":"demo","text":"LangChain helps orchestrate RAG workflows. Vector databases such as Weaviate and Pinecone retrieve relevant chunks.","metadata":{"source":"sample"}}'

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/query -ContentType application/json -Body '{"question":"Which vector databases are mentioned?"}'
```

## Architecture

```text
HTTP API -> RAGService -> Chunker -> VectorStore -> Retriever -> LLMClient
                         |          |              |
                         |          |              + fake offline LLM by default
                         |          + in-memory test store by default
                         + deterministic chunking for repeatable tests
```

## Production Extension Points

- `VectorStore`: replace the memory store with Weaviate or Pinecone.
- `LLMClient`: replace the fake LLM with OpenAI, Azure OpenAI, Anthropic, local Ollama, or vLLM.
- `RAGService`: add LangChain/LangGraph orchestration, tracing, reranking, or tool-calling.
- `api.py`: add authentication, rate limits, request tracing, and background ingestion workers.

## Weaviate Local Sketch

```powershell
docker compose up -d weaviate
```

The included compose file starts Weaviate for local development. The code defaults to memory storage to keep tests deterministic, but the service boundary is ready for a Weaviate adapter.

## Pinecone Sketch

Use environment variables rather than committing credentials:

```powershell
$env:VECTOR_PROVIDER="pinecone"
$env:PINECONE_API_KEY="..."
$env:PINECONE_INDEX="lemonio-rag-demo"
```

## Notes For Reviewers

This is a reference blueprint, not a claim that the exact code was deployed for a client. It is meant to show how I structure RAG systems so they are testable, vendor-portable, and maintainable.
