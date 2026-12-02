from typing import Annotated

from fastapi import Header

from errors import AppError
from security import decode_access_token
from store import store


def _bearer(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise AppError("Sign in to continue", 401)
    token = authorization.split(" ", 1)[1].strip()
    if not token:
        raise AppError("Sign in to continue", 401)
    return token


def get_current_user(authorization: Annotated[str | None, Header()] = None) -> dict:
    payload = decode_access_token(_bearer(authorization))
    user = store.get_user(str(payload.get("sub") or ""))
    if not user:
        raise AppError("Account not found", 401)
    return user


def get_optional_user(authorization: Annotated[str | None, Header()] = None) -> dict | None:
    if not authorization:
        return None
    try:
        return get_current_user(authorization)
    except AppError:
        return None


def admin_user(authorization: Annotated[str | None, Header()] = None) -> dict:
    user = get_current_user(authorization)
    if user.get("role") != "admin":
        raise AppError("Admin only", 403)
    return user
