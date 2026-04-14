"""High-level RAG retrieval — embeds query, searches ChromaDB, returns context string."""
from app.rag.embedder import embed_query
from app.rag.vector_store import query_collection
from app.core.logging import get_logger

logger = get_logger(__name__)

COLLECTION_NAME = "gpthub_files"
MAX_CONTEXT_LEN = 3000


class Retriever:
    async def retrieve(
        self,
        query: str,
        file_ids: list[str] | None = None,
        user_id: str | None = None,
        top_k: int = 5,
    ) -> str:
        query_vec = await embed_query(query)
        where = None
        if file_ids:
            where = {"file_id": {"$in": file_ids}}

        docs = await query_collection(
            collection_name=COLLECTION_NAME,
            query_embedding=query_vec,
            n_results=top_k,
            where=where,
        )

        if not docs:
            return ""

        combined = "\n\n---\n\n".join(docs)
        return combined[:MAX_CONTEXT_LEN]

    async def index_file(self, file_id: str, text: str) -> None:
        """Chunk and embed a file, storing in ChromaDB."""
        from app.rag.chunker import chunk_text
        from app.rag.embedder import embed_texts
        from app.rag.vector_store import upsert_chunks

        chunks = chunk_text(text)
        if not chunks:
            return

        embeddings = await embed_texts(chunks)
        await upsert_chunks(
            collection_name=COLLECTION_NAME,
            chunks=chunks,
            embeddings=embeddings,
            file_id=file_id,
        )
        logger.info("file_indexed", file_id=file_id, chunks=len(chunks))
