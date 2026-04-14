"""Validate image input and convert to base64 data URL if needed."""
import base64

SUPPORTED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
MAX_IMAGE_SIZE = 20 * 1024 * 1024  # 20 MB


def validate_image(content_type: str, size: int) -> None:
    if content_type not in SUPPORTED_IMAGE_TYPES:
        raise ValueError(f"Unsupported image type: {content_type}")
    if size > MAX_IMAGE_SIZE:
        raise ValueError(f"Image too large ({size} bytes). Max: {MAX_IMAGE_SIZE}")


def to_data_url(image_bytes: bytes, content_type: str = "image/jpeg") -> str:
    b64 = base64.b64encode(image_bytes).decode()
    return f"data:{content_type};base64,{b64}"
