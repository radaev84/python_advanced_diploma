from pydantic import BaseModel


class MediaUploadResponse(BaseModel):
    result: bool = True
    media_id: int
