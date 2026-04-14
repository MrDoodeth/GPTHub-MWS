"""Extract and validate URLs from user messages."""
import re

URL_RE = re.compile(r"https?://[^\s,>\"']+")


def extract_urls(text: str) -> list[str]:
    return URL_RE.findall(text)


def strip_urls(text: str) -> str:
    return URL_RE.sub("", text).strip()
