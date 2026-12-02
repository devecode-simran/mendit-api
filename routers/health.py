from fastapi import APIRouter

from config import settings
from models import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", app="MediDash", version=settings.app_version)
