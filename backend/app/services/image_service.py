"""Image service — VLM analysis and image generation."""
import base64
from typing import Optional

from app.services.mws_gpt_client import get_client
from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

_VALID_SIZES = {"1024x1024", "1792x1024", "1024x1792"}

_SYSTEM_SIZE = (
    "You are a parameter extractor for an image generation API. "
    "Given an image generation request, decide the best image size from ONLY these three options: "
    "1024x1024 (square, default), 1792x1024 (wide/landscape/16:9), 1024x1792 (tall/portrait/9:16). "
    "Reply with ONLY the size string and nothing else. "
    "Examples of triggers for 1792x1024: wide, banner, landscape, horizontal, горизонтальный, широкий, баннер, пейзаж, 16:9, 1920x1080. "
    "Examples of triggers for 1024x1792: tall, portrait, vertical, phone wallpaper, story, вертикальный, портрет, высокий, обои для телефона, 9:16. "
    "If no hint about shape or ratio is given, reply 1024x1024."
)


class ImageService:
    async def analyze(self, image_url: str, prompt: str = "Describe this image in detail.") -> str:
        """Send image to VLM model for analysis."""
        client = get_client()
        try:
            response = await client.chat.completions.create(
                model=settings.model_vlm,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": image_url}},
                        ],
                    }
                ],
            )
            return response.choices[0].message.content or ""
        except Exception as exc:
            logger.error("image_analyze_error", error=str(exc))
            raise

    async def analyze_bytes(self, image_bytes: bytes, prompt: str = "Describe this image.") -> str:
        b64 = base64.b64encode(image_bytes).decode()
        data_url = f"data:image/jpeg;base64,{b64}"
        return await self.analyze(data_url, prompt)

    async def _detect_size(self, prompt: str) -> str:
        """Use a lightweight LLM call to extract desired image dimensions from the prompt."""
        client = get_client()
        try:
            resp = await client.chat.completions.create(
                model=settings.model_router,
                messages=[
                    {"role": "system", "content": _SYSTEM_SIZE},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=20,
                temperature=0,
            )
            raw = resp.choices[0].message.content.strip()
            if raw in _VALID_SIZES:
                logger.info("image_size_detected", size=raw, prompt=prompt[:80])
                return raw
        except Exception as exc:
            logger.warning("image_size_detect_failed", error=str(exc))
        return "1024x1024"

    async def generate(self, prompt: str, size: Optional[str] = None) -> str:
        """Generate an image and return its URL."""
        if size is None:
            size = await self._detect_size(prompt)
        client = get_client()
        try:
            response = await client.images.generate(
                model=settings.model_image_gen,
                prompt=prompt,
                size=size,
                n=1,
            )
            return response.data[0].url or ""
        except Exception as exc:
            logger.error("image_generate_error", error=str(exc))
            raise
