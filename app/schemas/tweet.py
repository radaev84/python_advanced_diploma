from typing import List, Optional

from pydantic import BaseModel, Field


class TweetCreateRequest(BaseModel):
    tweet_data: str = Field(
        ..., min_length=1, max_length=500, description="Текст твита (1–500 символов)"
    )
    tweet_media_ids: Optional[List[int]] = Field(
        default=None, description="Массив ID загруженных медиа (опционально)"
    )


class TweetCreateResponse(BaseModel):
    result: bool = True
    tweet_id: int


class TweetDeleteResponse(BaseModel):
    result: bool
    deleted_tweet_id: int | None = None
    message: str = "Tweet deleted successfully"


class UserRef(BaseModel):
    id: int
    name: str


class MediaRef(BaseModel):
    file_path: str
    mime_type: Optional[str] = None


class LikeRef(BaseModel):
    user_id: int
    name: str


class TweetResponse(BaseModel):
    id: int
    content: str
    attachments: List[str]
    author: UserRef
    likes: List[LikeRef]


class FeedResponse(BaseModel):
    result: bool
    tweets: List[TweetResponse]


class LikeResponse(BaseModel):
    result: bool
    message: Optional[str] = None

    # class Config:
    #     from_attributes = True
