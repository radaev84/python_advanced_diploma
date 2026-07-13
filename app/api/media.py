import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Media, User
from app.schemas.media import MediaUploadResponse

from .common import get_current_user

router = APIRouter()

UPLOAD_DIR = Path("media")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post(
    "/medias",
    response_model=MediaUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Загрузить медиафайл",
    description="Загружает изображение/файл. Возвращает ID созданного медиа в БД.",
)
async def upload_media(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Валидация MIME
    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    # Создаём уникальное имя файла
    file_extension = file.filename.split(".")[-1]
    unique_filename = f"{current_user.id}_{uuid.uuid4()}.{file_extension}"
    file_path = f"{UPLOAD_DIR}/{unique_filename}"

    # Сохраняем файл
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    # Сохраняем в БД
    new_media = Media(
        user_id=current_user.id,
        file_path=str(file_path),
        mime_type=file.content_type,
    )
    db.add(new_media)
    db.commit()
    db.refresh(new_media)

    return MediaUploadResponse(result=True, media_id=new_media.id)
