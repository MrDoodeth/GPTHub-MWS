"""Fetch and parse web pages to plain text."""
import httpx
from bs4 import BeautifulSoup

from app.core.logging import get_logger

logger = get_logger(__name__)

MAX_TEXT_LEN = 8000


class WebParserService:
    async def fetch_text(self, url: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
                resp = await client.get(url, headers={"User-Agent": "GPTHub/0.1"})
                resp.raise_for_status()
                html = resp.text
        except Exception as exc:
            logger.error("web_fetch_error", url=url, error=str(exc))
            return ""

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        lines = [line for line in text.splitlines() if line.strip()]
        return "\n".join(lines)[:MAX_TEXT_LEN]
