import uuid
from datetime import datetime, timezone


def new_id() -> str:
    return str(uuid.uuid4())


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def truncate_str(s: str, max_len: int = 100) -> str:
    return s if len(s) <= max_len else s[:max_len] + "…"
