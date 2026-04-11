"""
Deep Research service — multi-hop research pipeline:
1. Decompose the user's question into focused sub-queries using a small LLM.
2. Web-search each sub-query.
3. Fetch and truncate content from top results.
4. Return a rich context string that is injected into the system prompt.
"""
import json

from app.config import settings
from app.core.logging import get_logger
from app.services.mws_gpt_client import get_client
from app.services.search_service import SearchService
from app.services.web_parser_service import WebParserService

logger = get_logger(__name__)

_DECOMPOSE_SYSTEM = """\
You are a research assistant. Break the user's question into 3 focused search queries \
that together would help answer it comprehensively.
Return ONLY a JSON array of strings, no markdown, no explanation.
Example: ["query one", "query two", "query three"]
"""

_MAX_QUERIES = 3
_MAX_RESULTS_PER_QUERY = 3
_MAX_SOURCES = 6
_MAX_CHARS_PER_SOURCE = 1500


async def _decompose_query(question: str) -> list[str]:
    """Use a small LLM to split the question into sub-queries."""
    try:
        client = get_client()
        response = await client.chat.completions.create(
            model=settings.model_router,
            messages=[
                {"role": "system", "content": _DECOMPOSE_SYSTEM},
                {"role": "user", "content": question[:800]},
            ],
            stream=False,
            max_tokens=200,
            temperature=0.2,
        )
        raw = (response.choices[0].message.content or "").strip()
        raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        queries = json.loads(raw)
        if isinstance(queries, list):
            return [str(q) for q in queries[:_MAX_QUERIES] if q]
    except Exception as exc:
        logger.warning("deep_research_decompose_failed", error=str(exc))

    # Fallback: use the original question as single query
    return [question]


async def run(question: str) -> str:
    """
    Full deep research pipeline.
    Returns a formatted context string suitable for injection into the system prompt.
    """
    logger.info("deep_research_start", question=question[:100])

    sub_queries = await _decompose_query(question)
    logger.info("deep_research_sub_queries", queries=sub_queries)

    search_svc = SearchService()
    web_svc = WebParserService()

    # Collect unique result URLs across all queries
    seen_urls: set[str] = set()
    ordered_results: list[dict] = []
    for query in sub_queries:
        try:
            results = await search_svc.search(query, max_results=_MAX_RESULTS_PER_QUERY)
            for r in results:
                url = r.get("url", "")
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    ordered_results.append(r)
        except Exception as exc:
            logger.warning("deep_research_search_failed", query=query, error=str(exc))

    # Fetch page content for top unique sources
    source_texts: list[str] = []
    for result in ordered_results[:_MAX_SOURCES]:
        url = result.get("url", "")
        title = result.get("title", url)
        try:
            text = await web_svc.fetch_text(url)
            if text:
                truncated = text[:_MAX_CHARS_PER_SOURCE]
                source_texts.append(f"### {title}\nURL: {url}\n\n{truncated}")
        except Exception as exc:
            logger.warning("deep_research_fetch_failed", url=url, error=str(exc))
            # Still include snippet from search result
            snippet = result.get("snippet", "")
            if snippet:
                source_texts.append(f"### {title}\nURL: {url}\n\n{snippet}")

    if not source_texts:
        return ""

    header = (
        f"[Deep Research Results for: {question[:200]}]\n"
        f"The following {len(source_texts)} sources were gathered from the web:\n\n"
    )
    return header + "\n\n---\n\n".join(source_texts)
