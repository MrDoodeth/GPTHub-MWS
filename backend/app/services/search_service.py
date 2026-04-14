"""Web search service — Yandex Search or Google Custom Search."""
import httpx

from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class SearchService:
    async def search(self, query: str, max_results: int = 5) -> list[dict]:
        if settings.yandex_search_api_key:
            return await self._yandex_search(query, max_results)
        if settings.google_search_api_key and settings.google_search_cx:
            return await self._google_search(query, max_results)
        logger.warning("no_search_api_configured")
        return []

    async def _yandex_search(self, query: str, max_results: int) -> list[dict]:
        url = "https://yandex.com/search/xml"
        params = {
            "apikey": settings.yandex_search_api_key,
            "query": query,
            "lr": "213",
            "type": "web",
        }
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
        # Parse XML response (simplified)
        from xml.etree import ElementTree as ET
        root = ET.fromstring(resp.text)
        results = []
        for doc in root.findall(".//doc")[:max_results]:
            title = doc.findtext("title") or ""
            url_el = doc.findtext("url") or ""
            snippet = doc.findtext("headline") or doc.findtext("passages/passage") or ""
            results.append({"title": title, "url": url_el, "snippet": snippet})
        return results

    async def _google_search(self, query: str, max_results: int) -> list[dict]:
        url = "https://www.googleapis.com/customsearch/v1"
        params = {
            "key": settings.google_search_api_key,
            "cx": settings.google_search_cx,
            "q": query,
            "num": min(max_results, 10),
        }
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
        data = resp.json()
        return [
            {"title": item.get("title", ""), "url": item.get("link", ""), "snippet": item.get("snippet", "")}
            for item in data.get("items", [])[:max_results]
        ]
