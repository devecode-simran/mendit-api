from fastapi import APIRouter

from models import AdminStats
from services.admin import get_stats

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStats)
def admin_stats() -> AdminStats:
    return get_stats()
