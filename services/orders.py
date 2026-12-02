from datetime import datetime

from config import settings
from errors import AppError
from models import Address, Order, OrderCreate, OrderItem
from pricing import quote
from store import store


def create_order(payload: OrderCreate, user_id: str | None = None) -> Order:
    if not payload.items:
        raise AppError("Cart is empty", 400)

    order_items: list[OrderItem] = []
    subtotal = 0.0
    needs_rx = False

    for line in payload.items:
        med = store.get_medicine(line.medicine_id)
        if not med:
            raise AppError(f"Medicine {line.medicine_id} not found", 404)
        if med["stock"] < line.quantity:
            raise AppError(f"{med['name']} is out of stock", 400)
        if med["prescription_required"]:
            needs_rx = True
        subtotal += med["price"] * line.quantity
        order_items.append(
            OrderItem(
                medicine_id=med["id"],
                name=med["name"],
                quantity=line.quantity,
                price=med["price"],
                prescription_required=med["prescription_required"],
            )
        )

    if needs_rx and not payload.prescription_id and not payload.doctor_callback:
        raise AppError("Upload a prescription or request a doctor callback before checkout", 400)

    totals = quote(subtotal)
    order_id = store.next_order_id(datetime.now().strftime("%Y%m%d"))
    order = Order(
        id=order_id,
        user_id=user_id,
        items=order_items,
        subtotal=round(subtotal, 2),
        delivery_fee=totals.delivery_fee,
        discount=totals.discount,
        total=totals.total,
        payment_method=payload.payment_method,
        address=payload.address or Address(),
        status="Out for delivery",
        created_at=datetime.now().isoformat(timespec="seconds"),
        eta_minutes=settings.eta_minutes,
        prescription_id=payload.prescription_id,
    )
    store.add_order(order.model_dump())
    saved = store.get_order(order_id)
    return Order(**saved) if saved else order


def list_orders(user: dict) -> list[dict]:
    admin = user.get("role") == "admin"
    return store.list_orders(user_id=user["id"], admin=admin)


def get_order(order_id: str, user: dict) -> dict:
    order = store.get_order(order_id)
    if not order:
        raise AppError("Order not found", 404)
    if user.get("role") != "admin" and order.get("user_id") not in (None, user["id"]):
        raise AppError("Order not found", 404)
    return order
