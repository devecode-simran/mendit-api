from fastapi import APIRouter, Depends

from deps import admin_user
from models import AdminStats
from services.admin import get_stats

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStats)
def admin_stats(_: dict = Depends(admin_user)) -> AdminStats:
    return get_stats()
