from datetime import datetime, timezone

from config import CHUNK_OVERLAP_TOKENS, CHUNK_SIZE_TOKENS, TOP_K
from document_loader import load_document_pages
from ollama_client import generate_answer
from text_chunker import chunk_pages
from vector_store import VectorStore


store = VectorStore()

VAGUE_DOCUMENT_QUERIES = {
    "tell me about this document",
    "tell me about the document",
    "summarise this document",
    "summarize this document",
    "summarise the document",
    "summarize the document",
    "what is this document about",
    "what is the document about",
    "give me a summary",
    "summary",
    "summarise",
    "summarize",
}


def ingest_document(file_path, source_name, file_url=None, file_path_metadata=None):
    pages = load_document_pages(file_path)
    chunks = chunk_pages(
        pages,
        chunk_size=CHUNK_SIZE_TOKENS,
        overlap=CHUNK_OVERLAP_TOKENS,
    )
    upload_timestamp = datetime.now(timezone.utc).isoformat()
    stored_count = store.add_chunks(
        chunks,
        source_name=source_name,
        upload_timestamp=upload_timestamp,
        file_url=file_url,
        file_path=file_path_metadata,
    )
    return {
        "source": source_name,
        "chunks": stored_count,
        "file_url": file_url,
        "file_path": file_path_metadata,
    }


def answer_question(question, top_k=TOP_K, selected_document=None):
    retrieval_count = min(int(top_k or TOP_K), TOP_K)
    retrieval_query = _rewrite_query_for_retrieval(question, selected_document)
    chunks = store.search(
        retrieval_query,
        top_k=retrieval_count,
        selected_document=selected_document,
    )
    if not chunks:
        return {
            "answer": "I don't know",
            "sources": [],
        }

    deduped_chunks = _deduplicate_sources(chunks)
    answer = generate_answer(question, deduped_chunks[:TOP_K])
    return {"answer": answer, "sources": _format_sources(deduped_chunks)}


def _rewrite_query_for_retrieval(question, selected_document=None):
    clean_question = _normalize_question(question)
    if not selected_document or clean_question not in VAGUE_DOCUMENT_QUERIES:
        return question

    return (
        f"Summary and overview of {selected_document}. "
        "Main topic, purpose, key points, important facts, conclusions, and recommendations."
    )


def _normalize_question(question):
    return " ".join(question.lower().strip().rstrip("?!.").split())


def _deduplicate_sources(chunks):
    seen = set()
    unique_chunks = []

    for chunk in chunks:
        key = (chunk.get("source"), chunk.get("chunk_index"))
        if key in seen:
            continue
        seen.add(key)
        unique_chunks.append(chunk)

    return unique_chunks


def _format_sources(chunks):
    return [
        {
            "source": chunk.get("source"),
            "page_number": chunk.get("page_number"),
            "snippet": chunk.get("snippet"),
            "chunk_index": chunk.get("chunk_index"),
            "timestamp": chunk.get("timestamp"),
            "file_url": chunk.get("file_url"),
            "file_path": chunk.get("file_path"),
        }
        for chunk in chunks
    ]
