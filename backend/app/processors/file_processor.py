"""Validate and identify uploaded files."""
SUPPORTED_FILE_TYPES = {
    "text/plain",
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/csv",
    "application/json",
    "text/markdown",
}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


def validate_file(content_type: str, size: int) -> None:
    if size > MAX_FILE_SIZE:
        raise ValueError(f"File too large ({size} bytes). Max: {MAX_FILE_SIZE}")


def is_indexable(content_type: str, filename: str) -> bool:
    """Returns True if the file can be indexed into RAG."""
    if content_type in SUPPORTED_FILE_TYPES:
        return True
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext in {"txt", "md", "pdf", "docx", "csv", "json"}
