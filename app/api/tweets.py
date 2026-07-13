import os

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import *
from app.schemas.tweet import *

from .common import get_current_user

router = APIRouter()


@router.post(
    "/tweets",
    response_model=TweetCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новый твит",
    description="Создаёт твит от имени авторизованного пользователя. "
    "Принимает текст и опциональный список ID медиафайлов.",
)
def create_tweet(
    tweet: TweetCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    new_tweet = Tweet(
        content=tweet.tweet_data,
        author_id=current_user.id,
        created_at=datetime.now(timezone.utc),
    )
    db.add(new_tweet)
    db.commit()
    db.refresh(new_tweet)

    if tweet.tweet_media_ids is not None and len(tweet.tweet_media_ids) != 0:
        for media_id in tweet.tweet_media_ids:
            media = (
                db.query(Media)
                .filter(Media.id == media_id, Media.user_id == current_user.id)
                .first()
            )
            if not media:
                raise HTTPException(
                    status_code=400, detail=f"Media ID not found: {media_id}"
                )
            media.tweet_id = new_tweet.id
            db.commit()

    return TweetCreateResponse(result=True, tweet_id=new_tweet.id)


@router.delete(
    "/tweets/{tweet_id}",
    response_model=TweetDeleteResponse,
    summary="Удалить твит (и связанные медиа)",
    description="Удаляет твит, если он принадлежит текущему пользователю. "
    "Благодаря ondelete='CASCADE' в БД, удаляются и лайки, и медиа (строки). "
    "Файлы с диска удаляются явно в этом обработчике.",
)
def delete_tweet(
    tweet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Проверка, что твит принадлежит пользователю
    tweet = (
        db.query(Tweet)
        .filter(Tweet.id == tweet_id, Tweet.author_id == current_user.id)
        .first()
    )
    if not tweet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tweet not found or you are not the author",
        )
    media_paths = [m.file_path for m in tweet.medias]

    # Удаляем твит: в БД каскадно удалятся likes и media (строки)
    db.delete(tweet)
    db.commit()

    # Удаляем файлы с диска (если они есть и лежат локально)
    for path in media_paths:
        try:
            if path and os.path.exists(path):
                os.remove(path)
        except OSError:
            # Логируем ошибку, но не прерываем ответ API
            pass

    return TweetDeleteResponse(
        result=True,
        deleted_tweet_id=tweet_id,
        message="Tweet and associated media deleted",
    )


@router.post(
    "/tweets/{tweet_id}/likes",
    response_model=LikeResponse,
    summary="Поставить отметку «Нравится» на твит",
    description="Добавляет текущему пользователю отметку «Нравится» на данный твит",
)
def like_tweet(
    tweet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Проверяем, не лайкал ли уже пользователь этот твит
    existing_like = (
        db.query(Like)
        .filter(Like.user_id == current_user.id, Like.tweet_id == tweet_id)
        .first()
    )

    if existing_like:
        return LikeResponse(result=True, message="User already liked this tweet")

    db_like = Like(user_id=current_user.id, tweet_id=tweet_id)
    db.add(db_like)
    db.commit()

    return LikeResponse(result=True, message="Like added successfully")


@router.delete(
    "/tweets/{tweet_id}/likes",
    response_model=LikeResponse,
    summary="Убрать отметку «Нравится» с твита",
    description="Удаляет текущему пользователю отметку «Нравится» с данного твита",
)
def unlike_tweet(
    tweet_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db.query(Like).filter(
        Like.user_id == current_user.id, Like.tweet_id == tweet_id
    ).delete()
    db.commit()

    return LikeResponse(result=True, message="Like removed successfully")


@router.get(
    "/tweets",
    response_model=FeedResponse,
    summary="Получить ленту твитов (сортировка по популярности)",
    description="Возвращает ленту с твитами пользователей, на которых подписан текущий пользователь, отсортированными по количеству лайков (по убыванию)",
)
def get_feed(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    # Получаем ID пользователей, на которых подписан текущий пользователь
    following_ids = [f.followee.id for f in current_user.following]

    # Получаем твиты от этих пользователей, отсортированные по количеству лайков (по убыванию)
    tweets = (
        db.query(Tweet)
        .filter(Tweet.author_id.in_(following_ids))
        .outerjoin(Like)
        .group_by(Tweet.id)
        .order_by(
            func.count(Like.id).desc(), Tweet.created_at.desc()
        )  # Сортировка по количеству лайков (по убыванию), затем по дате создания
        .all()
    )

    # Формируем ответ (ленту)
    result_tweets = []
    for tweet in tweets:
        attachments = [m.file_path for m in tweet.medias]
        likes = [
            LikeRef(user_id=like.user.id, name=like.user.name) for like in tweet.likes
        ]

        result_tweets.append(
            TweetResponse(
                id=tweet.id,
                content=tweet.content,
                attachments=attachments,
                author=UserRef(id=tweet.author.id, name=tweet.author.name),
                likes=likes,
            )
        )

    return FeedResponse(result=True, tweets=result_tweets)
