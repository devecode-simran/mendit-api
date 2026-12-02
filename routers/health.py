from fastapi import APIRouter
from sqlalchemy import text

from config import settings
from db.session import get_engine
from models import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    database = "ok"
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        database = "error"
    return HealthResponse(status="ok" if database == "ok" else "degraded", app="MediDash", version=settings.app_version, database=database)
