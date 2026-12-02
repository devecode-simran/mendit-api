from fastapi import APIRouter, Depends

from deps import get_current_user
from models import AuthResponse, LoginRequest, RegisterRequest, UserPublic
from services import auth as auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=AuthResponse)
def register(payload: RegisterRequest) -> AuthResponse:
    return AuthResponse(**auth_service.register(payload.name, payload.email, payload.password, payload.phone))


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest) -> AuthResponse:
    return AuthResponse(**auth_service.login(payload.email, payload.password))


@router.get("/me", response_model=UserPublic)
def me(user: dict = Depends(get_current_user)) -> UserPublic:
    return UserPublic(**user)
