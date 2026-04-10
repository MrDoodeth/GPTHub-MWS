"""Image service — VLM analysis and image generation."""
import base64

from app.services.mws_gpt_client import get_client
from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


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

    async def generate(self, prompt: str, size: str = "1024x1024") -> str:
        """Generate an image and return its URL."""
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
