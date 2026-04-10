"""Creates embeddings via MWS GPT embeddings endpoint."""
from app.services.mws_gpt_client import get_client
from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


async def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    client = get_client()
    try:
        response = await client.embeddings.create(
            model=settings.model_embedding,
            input=texts,
        )
        return [item.embedding for item in response.data]
    except Exception as exc:
        logger.error("embed_error", error=str(exc))
        # Return zero vectors as fallback (degraded mode)
        return [[0.0] * 1536 for _ in texts]


async def embed_query(query: str) -> list[float]:
    vectors = await embed_texts([query])
    return vectors[0] if vectors else [0.0] * 1536
