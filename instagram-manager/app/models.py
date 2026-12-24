from pydantic import BaseModel, Field
from typing import List, Optional


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, description="Instagram username")
    password: str = Field(..., min_length=1, description="Instagram password")


class TwoFARequest(BaseModel):
    username: str
    password: str
    code: str = Field(..., min_length=6, max_length=6, description="2FA code")


class SessionLoginRequest(BaseModel):
    username: Optional[str] = Field("", description="Nom d'utilisateur (optionnel : déduit du sessionid)")
    sessionid: str = Field(..., min_length=10, description="Cookie sessionid d'une session Instagram connectée")


class LoginResponse(BaseModel):
    success: bool
    requires_2fa: bool = False
    message: str
    user_id: Optional[str] = None


class UserResponse(BaseModel):
    username: str
    full_name: Optional[str] = None
    pk: str
    is_protected: bool = False


class AnalysisResponse(BaseModel):
    followers_count: int
    following_count: int
    non_followers_count: int
    non_followers: List[UserResponse]


class UnfollowRequest(BaseModel):
    user_pks: List[str]


class ExceptionRequest(BaseModel):
    username: str


class UnfollowResponse(BaseModel):
    message: str
    total: int
