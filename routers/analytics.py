from fastapi import APIRouter, Depends

from deps import admin_user, get_optional_user
from models import AnalyticsBatch, ProductMetrics
from services.analytics import compute_product_metrics, stamp_event
from store import store

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.post("/events")
def ingest_events(payload: AnalyticsBatch, user: dict | None = Depends(get_optional_user)):
    user_id = user["id"] if user else None
    rows = [stamp_event(event.model_dump(), user_id) for event in payload.events if event.name]
    store.add_analytics_events(rows)
    return {"accepted": len(rows)}


@router.get("/metrics", response_model=ProductMetrics)
def product_metrics(_: dict = Depends(admin_user)) -> ProductMetrics:
    return compute_product_metrics(store.list_analytics_events())
