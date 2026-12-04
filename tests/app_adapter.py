
from typing import Any

from app.rag.workflow import ask


def run_supportsync(question: str) -> dict[str, Any]:
    """
    Execute the actual SupportSync LangGraph workflow
    and capture its output for RAG evaluation.
    """

    result = ask(question)

    # Extract retrieved Pinecone documents.
    kb_docs = result.get("kb_docs", [])

    contexts = [
        doc.page_content
        for doc in kb_docs
    ]

    # Extract chunk identifiers where available.
    chunk_ids = [
        str(
            doc.metadata.get("chunk_id")
            or doc.metadata.get("id")
            or doc.metadata.get("_id")
        )
        for doc in kb_docs
        if (
            doc.metadata.get("chunk_id")
            or doc.metadata.get("id")
            or doc.metadata.get("_id")
        )
    ]

    return {
        "answer": result.get("answer", ""),
        "contexts": contexts,
        "chunk_ids": chunk_ids,
        "source_used": result.get("source_used", ""),
        "web_results": result.get("web_results", ""),
        "trace": result.get("trace", []),
        "citations": result.get("citations", [])
    }
