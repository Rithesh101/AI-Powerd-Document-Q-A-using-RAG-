import re


def chunk_text(text, chunk_size=500, overlap=75):
    words = _tokenize_words(text)
    if not words:
        return []

    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end]).strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(words):
            break
        start = max(end - overlap, start + 1)

    return chunks


def chunk_pages(pages, chunk_size=500, overlap=75):
    chunks = []

    for page in pages:
        page_chunks = chunk_text(
            page.get("text", ""),
            chunk_size=chunk_size,
            overlap=overlap,
        )
        for chunk in page_chunks:
            chunks.append(
                {
                    "text": chunk,
                    "page_number": page.get("page_number"),
                }
            )

    return chunks


def _tokenize_words(text):
    # Simple token approximation keeps dependencies light and matches the 500-token goal closely enough for RAG chunking.
    return re.findall(r"\S+", text)
