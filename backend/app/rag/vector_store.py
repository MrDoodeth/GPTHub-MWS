"""ChromaDB vector store wrapper (sync HttpClient via asyncio.to_thread)."""
import asyncio
import chromadb

from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

_chroma_client: "chromadb.HttpClient | None" = None


def _get_client() -> "chromadb.HttpClient":
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.HttpClient(
            host=settings.chroma_host,
            port=settings.chroma_port,
        )
    return _chroma_client


def _upsert_sync(
    collection_name: str,
    chunks: list[str],
    embeddings: list[list[float]],
    file_id: str,
) -> None:
    client = _get_client()
    collection = client.get_or_create_collection(collection_name)
    ids = [f"{file_id}_{i}" for i in range(len(chunks))]
    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[{"file_id": file_id} for _ in chunks],
    )


def _query_sync(
    collection_name: str,
    query_embedding: list[float],
    n_results: int,
    where: dict | None,
) -> list[str]:
    client = _get_client()
    collection = client.get_or_create_collection(collection_name)
    kwargs: dict = dict(query_embeddings=[query_embedding], n_results=n_results)
    if where:
        kwargs["where"] = where
    results = collection.query(**kwargs)
    return results.get("documents", [[]])[0]


async def upsert_chunks(
    collection_name: str,
    chunks: list[str],
    embeddings: list[list[float]],
    file_id: str,
) -> None:
    await asyncio.to_thread(_upsert_sync, collection_name, chunks, embeddings, file_id)


async def query_collection(
    collection_name: str,
    query_embedding: list[float],
    n_results: int = 5,
    where: dict | None = None,
) -> list[str]:
    try:
        return await asyncio.to_thread(_query_sync, collection_name, query_embedding, n_results, where)
    except Exception as exc:
        logger.error("chroma_query_error", error=str(exc))
        return []
