import uuid

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

from config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL


class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(name=COLLECTION_NAME)
        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)

    def add_chunks(self, chunks, source_name, upload_timestamp, file_url=None, file_path=None):
        if not chunks:
            return 0

        ids = [str(uuid.uuid4()) for _ in chunks]
        chunk_texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedding_model.encode(chunk_texts).tolist()
        metadatas = []
        for index, chunk in enumerate(chunks):
            metadata = {
                "source": source_name,
                "chunk_index": index,
                "text": chunk["text"],
                "snippet": _make_snippet(chunk["text"]),
                "timestamp": upload_timestamp,
                "file_url": file_url or "",
                "file_path": file_path or "",
            }
            if chunk.get("page_number") is not None:
                metadata["page_number"] = chunk["page_number"]
            metadatas.append(metadata)

        self.collection.add(
            ids=ids,
            documents=chunk_texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return len(chunks)

    def search(self, query, top_k=4, selected_document=None):
        query_embedding = self.embedding_model.encode([query]).tolist()[0]
        where_filter = {"source": selected_document} if selected_document else None
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_filter,
            include=["documents", "metadatas", "distances"],
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        return [
            {
                "text": metadata.get("text", document),
                "source": metadata.get("source", "unknown"),
                "chunk_index": metadata.get("chunk_index"),
                "snippet": metadata.get("snippet", ""),
                "timestamp": metadata.get("timestamp"),
                "file_url": metadata.get("file_url"),
                "file_path": metadata.get("file_path"),
                "page_number": metadata.get("page_number"),
                "distance": distance,
            }
            for document, metadata, distance in zip(documents, metadatas, distances)
        ]


def _make_snippet(text, max_length=200):
    snippet = " ".join(text.split())
    if len(snippet) <= max_length:
        return snippet
    return snippet[:max_length].rstrip() + "..."
