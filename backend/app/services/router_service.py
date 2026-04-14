"""Detects the type of a user request to inform model routing."""
import re
from enum import StrEnum


class RequestType(StrEnum):
    TEXT = "text"
    IMAGE_ANALYSIS = "image_analysis"
    IMAGE_GENERATION = "image_generation"
    AUDIO = "audio"
    FILE_QA = "file_qa"
    SEARCH = "search"
    WEB_PARSE = "web_parse"


_GEN_PATTERNS = re.compile(
    r"\b(нарисуй|сгенерируй|создай изображение|draw|generate image|create image|make an image)\b",
    re.IGNORECASE,
)
_SEARCH_PATTERNS = re.compile(
    r"\b(найди|поищи|search for|what is the latest|current news|find information)\b",
    re.IGNORECASE,
)
_URL_PATTERN = re.compile(r"https?://\S+")


def detect_request_type(
    message: str,
    has_image: bool = False,
    has_audio: bool = False,
    has_file: bool = False,
) -> RequestType:
    if has_audio:
        return RequestType.AUDIO
    if has_image:
        return RequestType.IMAGE_ANALYSIS
    if has_file:
        return RequestType.FILE_QA
    if _GEN_PATTERNS.search(message):
        return RequestType.IMAGE_GENERATION
    if _URL_PATTERN.search(message):
        return RequestType.WEB_PARSE
    if _SEARCH_PATTERNS.search(message):
        return RequestType.SEARCH
    return RequestType.TEXT
