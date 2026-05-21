from __future__ import annotations

from typing import List
import chromadb
from app.core.config import settings


def _chunks(text: str, size: int, overlap: int) -> List[str]:
    if not text:
        return []
    if size <= overlap:
        overlap = 0
    step = max(1, size - overlap)
    return [text[i : i + size] for i in range(0, len(text), step)]


def _client() -> chromadb.PersistentClient:
    settings.vector_db_dir.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(settings.vector_db_dir))


def index_paper_content(paper_id: int, content: str) -> int:
    client = _client()
    collection = client.get_or_create_collection("papers")
    chunks = _chunks(content, settings.chunk_size, settings.chunk_overlap)
    if not chunks:
        return 0

    ids = [f"{paper_id}-{idx}" for idx in range(len(chunks))]
    metadatas = [{"paper_id": paper_id, "chunk_index": idx} for idx in range(len(chunks))]

    # replace previous chunks for same paper
    existing = collection.get(where={"paper_id": paper_id})
    if existing and existing.get("ids"):
        collection.delete(ids=existing["ids"])

    collection.add(ids=ids, documents=chunks, metadatas=metadatas)
    return len(chunks)


def query_paper_context(paper_id: int, query: str, top_k: int = 6) -> str:
    client = _client()
    collection = client.get_or_create_collection("papers")
    result = collection.query(query_texts=[query], n_results=top_k, where={"paper_id": paper_id})
    docs = result.get("documents", [[]])[0]
    return "\n\n".join(docs)
