from fastapi import APIRouter, Depends, UploadFile, File as FastAPIFile
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.dependencies import get_current_user, get_db
from app.models.user import User
from app.models.file import File
from app.services.file_service import FileService
from app.core.exceptions import NotFoundError

router = APIRouter()


class FileResponse(BaseModel):
    id: str
    filename: str
    content_type: str
    size: int
    indexed: bool


@router.post("/upload", response_model=FileResponse, status_code=201)
async def upload_file(
    file: UploadFile = FastAPIFile(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = FileService(db)
    record = await svc.upload(user_id=user.id, upload=file)
    return FileResponse(
        id=record.id,
        filename=record.filename,
        content_type=record.content_type,
        size=record.size,
        indexed=record.indexed,
    )


@router.get("/", response_model=list[FileResponse])
async def list_files(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(File).where(File.user_id == user.id))
    files = result.scalars().all()
    return [
        FileResponse(id=f.id, filename=f.filename, content_type=f.content_type, size=f.size, indexed=f.indexed)
        for f in files
    ]


@router.delete("/{file_id}", status_code=204)
async def delete_file(
    file_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    record = await db.get(File, file_id)
    if not record or record.user_id != user.id:
        raise NotFoundError("File not found")
    svc = FileService(db)
    await svc.delete(record)
