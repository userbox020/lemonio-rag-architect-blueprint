from rag_architect_demo.llm import FakeLLMClient
from rag_architect_demo.models import Document
from rag_architect_demo.service import RAGService
from rag_architect_demo.vectorstore import MemoryVectorStore


def test_ingest_and_query_returns_relevant_context() -> None:
    service = RAGService(vector_store=MemoryVectorStore(), llm=FakeLLMClient())

    chunks = service.ingest(
        Document(
            document_id="ai-stack",
            text=(
                "LangChain can orchestrate RAG workflows. "
                "Vector databases such as Weaviate and Pinecone retrieve relevant chunks. "
                "FastAPI exposes the application boundary for product teams."
            ),
            metadata={"source": "demo"},
        )
    )

    answer = service.query("Which vector databases are used for retrieval?")

    assert chunks == 1
    assert "Weaviate" in answer.answer
    assert "Pinecone" in answer.answer
    assert answer.citations == ["ai-stack:0"]


def test_query_without_context_returns_safe_answer() -> None:
    service = RAGService(vector_store=MemoryVectorStore(), llm=FakeLLMClient())

    answer = service.query("What is the deployment target?")

    assert "do not have enough" in answer.answer
    assert answer.citations == []
