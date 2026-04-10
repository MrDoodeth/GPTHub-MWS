"""File service — upload/download/delete via MinIO, extract text for RAG."""
import io
import uuid

from fastapi import UploadFile
from minio import Minio
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.file import File
from app.core.logging import get_logger

logger = get_logger(__name__)

_minio: Minio | None = None


def get_minio() -> Minio:
    global _minio
    if _minio is None:
        _minio = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )
        if not _minio.bucket_exists(settings.minio_bucket):
            _minio.make_bucket(settings.minio_bucket)
    return _minio


class FileService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def upload(self, user_id: str, upload: UploadFile) -> File:
        data = await upload.read()
        object_key = f"{user_id}/{uuid.uuid4()}/{upload.filename}"

        minio = get_minio()
        minio.put_object(
            settings.minio_bucket,
            object_key,
            io.BytesIO(data),
            length=len(data),
            content_type=upload.content_type or "application/octet-stream",
        )

        record = File(
            user_id=user_id,
            filename=upload.filename,
            content_type=upload.content_type or "application/octet-stream",
            size=len(data),
            object_key=object_key,
        )
        self.db.add(record)
        await self.db.commit()
        await self.db.refresh(record)
        return record

    async def get_bytes(self, record: File) -> bytes:
        minio = get_minio()
        response = minio.get_object(settings.minio_bucket, record.object_key)
        return response.read()

    async def delete(self, record: File) -> None:
        try:
            minio = get_minio()
            minio.remove_object(settings.minio_bucket, record.object_key)
        except Exception as exc:
            logger.warning("minio_delete_failed", error=str(exc))
        await self.db.delete(record)
        await self.db.commit()

    async def extract_text(self, record: File) -> str:
        """Extract plain text from supported file types."""
        data = await self.get_bytes(record)
        ct = record.content_type

        if ct == "text/plain" or record.filename.endswith(".txt"):
            return data.decode("utf-8", errors="replace")

        if ct == "application/pdf" or record.filename.endswith(".pdf"):
            try:
                import pypdf
                reader = pypdf.PdfReader(io.BytesIO(data))
                return "\n".join(page.extract_text() or "" for page in reader.pages)
            except ImportError:
                return "[PDF extraction requires pypdf]"

        # Fallback: try UTF-8
        try:
            return data.decode("utf-8", errors="replace")
        except Exception:
            return ""
