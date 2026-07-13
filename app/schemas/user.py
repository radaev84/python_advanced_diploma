from typing import Optional

from pydantic import BaseModel


class UserProfileResponse(BaseModel):
    result: bool
    user: dict


class FollowUnfollowResponse(BaseModel):
    result: bool
    message: Optional[str] = None
