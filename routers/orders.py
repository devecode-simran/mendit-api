from fastapi import APIRouter

from models import Order, OrderCreate, Tracking
from services import orders as order_service
from services.tracking import get_tracking

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.post("", response_model=Order)
def create_order(payload: OrderCreate) -> Order:
    return order_service.create_order(payload)


@router.get("")
def list_orders():
    return order_service.list_orders()


@router.get("/{order_id}")
def get_order(order_id: str):
    return order_service.get_order(order_id)


@router.get("/{order_id}/tracking", response_model=Tracking)
def tracking(order_id: str) -> Tracking:
    return get_tracking(order_id)
