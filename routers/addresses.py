from fastapi import APIRouter, Depends

from deps import get_current_user
from models import Payment, SavedAddress
from store import store

router = APIRouter(tags=["account"])


@router.get("/api/addresses", response_model=list[SavedAddress])
def list_addresses(user: dict = Depends(get_current_user)) -> list[dict]:
    return store.list_addresses(user["id"])


@router.get("/api/payments", response_model=list[Payment])
def list_payments(user: dict = Depends(get_current_user)) -> list[dict]:
    return store.list_payments(user_id=user["id"], admin=user.get("role") == "admin")
