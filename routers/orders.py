from fastapi import APIRouter, Depends

from deps import get_current_user
from models import Order, OrderCreate, Tracking
from services import orders as order_service
from services.tracking import get_tracking

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.post("", response_model=Order)
def create_order(payload: OrderCreate, user: dict = Depends(get_current_user)) -> Order:
    return order_service.create_order(payload, user_id=user["id"])


@router.get("")
def list_orders(user: dict = Depends(get_current_user)):
    return order_service.list_orders(user)


@router.get("/{order_id}")
def get_order(order_id: str, user: dict = Depends(get_current_user)):
    return order_service.get_order(order_id, user)


@router.get("/{order_id}/tracking", response_model=Tracking)
def tracking(order_id: str, user: dict = Depends(get_current_user)) -> Tracking:
    order_service.get_order(order_id, user)
    return get_tracking(order_id)
