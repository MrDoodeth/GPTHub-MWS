"""Voice service — STT (transcription) and TTS via MWS GPT audio endpoints."""
import io

from app.services.mws_gpt_client import get_client
from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class VoiceService:
    async def transcribe(self, audio_bytes: bytes, filename: str = "audio.webm") -> str:
        """Speech-to-text using Whisper-compatible endpoint."""
        client = get_client()
        try:
            audio_file = io.BytesIO(audio_bytes)
            audio_file.name = filename
            response = await client.audio.transcriptions.create(
                model=settings.model_asr,
                file=audio_file,
            )
            return response.text
        except Exception as exc:
            logger.error("stt_error", error=str(exc))
            raise

    async def synthesize(self, text: str, voice: str = "alloy") -> bytes:
        """Text-to-speech stub — returns audio bytes if TTS endpoint is available."""
        client = get_client()
        try:
            response = await client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=text,
            )
            return response.content
        except Exception as exc:
            logger.warning("tts_not_available", error=str(exc))
            return b""
