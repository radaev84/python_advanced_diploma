from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.db.database import get_db
from app.db.models import Follow, User
from app.schemas.user import FollowUnfollowResponse, UserProfileResponse

from .common import get_current_user

router = APIRouter()


@router.post(
    "/users/{user_id}/follow",
    response_model=FollowUnfollowResponse,
    summary="Зафоловить другого пользователя",
    description="Добавляет текущему пользователю подписку на данного пользователя",
)
def follow_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot follow yourself")

    # Проверяем, не подписан ли уже пользователь
    existing_follow = (
        db.query(Follow)
        .filter(
            Follow.follower_id == current_user.id,
            Follow.followee_id == user_id,
        )
        .first()
    )

    if existing_follow:
        return FollowUnfollowResponse(result=True, message="Already following")

    db_follow = Follow(follower_id=current_user.id, followee_id=user_id)
    db.add(db_follow)
    db.commit()

    return FollowUnfollowResponse(result=True, message="Following added")


@router.delete(
    "/users/{user_id}/follow",
    response_model=FollowUnfollowResponse,
    summary="Убрать подписку на пользователя",
    description="Удаляет текущему пользователю подписку на данного пользователя",
)
def unfollow_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db.query(Follow).filter(
        Follow.follower_id == current_user.id,
        Follow.followee_id == user_id,
    ).delete()
    db.commit()

    return FollowUnfollowResponse(result=True, message="Following removed")


@router.get(
    "/users/me",
    response_model=UserProfileResponse,
    summary="Профиль текущего пользователя",
    description="Возвращает профиль пользователя, аутентифицированного по api-key. "
    "Включает списки подписчиков и подписок.",
)
def get_me(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = db.query(User).filter(User.id == current_user.id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    following_users = [
        {"id": f.followee.id, "name": f.followee.name} for f in user.following
    ]

    followers_users = [
        {"id": f.follower.id, "name": f.follower.name} for f in user.followers
    ]

    response_data = {
        "result": True,
        "user": {
            "id": user.id,
            "name": user.name,
            "followers": followers_users,
            "following": following_users,
        },
    }

    return UserProfileResponse(**response_data)


@router.get(
    "/users/{user_id}",
    response_model=UserProfileResponse,
    summary="Профиль пользователя указанного ID",
    description="Возвращает информацию о произвольном профиле пользователя по его ID. "
    "Включает списки подписчиков и подписок.",
)
def get_user_profile(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    authorized_user = db.query(User).filter(User.id == current_user.id).first()
    if not authorized_user:
        raise HTTPException(
            status_code=401, detail="User not authenticated or api_key is invalid"
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Подписки пользователя (он — follower): берём followee (на кого подписан)
    following_users = [
        {"id": f.followee.id, "name": f.followee.name} for f in user.following
    ]

    # Те, кто подписан на пользователя (он — followee): берём follower (кто подписался)
    followers_users = [
        {"id": f.follower.id, "name": f.follower.name} for f in user.followers
    ]

    response_data = {
        "result": True,
        "user": {
            "id": user.id,
            "name": user.name,
            "followers": followers_users,
            "following": following_users,
        },
    }

    return UserProfileResponse(**response_data)
