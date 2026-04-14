"""Validate and prepare audio data before STT."""
SUPPORTED_AUDIO_TYPES = {"audio/webm", "audio/wav", "audio/mpeg", "audio/ogg", "audio/mp4"}
MAX_AUDIO_SIZE = 25 * 1024 * 1024  # 25 MB (Whisper limit)


def validate_audio(content_type: str, size: int) -> None:
    if content_type not in SUPPORTED_AUDIO_TYPES:
        raise ValueError(f"Unsupported audio type: {content_type}")
    if size > MAX_AUDIO_SIZE:
        raise ValueError(f"Audio file too large ({size} bytes). Max: {MAX_AUDIO_SIZE}")
