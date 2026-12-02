from config import settings
from errors import AppError
from models import Tracking, TrackingStep
from store import store


def get_tracking(order_id: str) -> Tracking:
    order = store.get_order(order_id)
    if not order:
        raise AppError("Order not found", 404)

    status = order["status"]
    delivered = status == "Delivered"
    out = status in ("Out for delivery", "Delivered")

    steps = [
        TrackingStep(
            key="confirmed",
            label="Order confirmed",
            completed=True,
            current=False,
            time="Just now" if not delivered else "Confirmed",
        ),
        TrackingStep(key="preparing", label="Pharmacy preparing", completed=True, current=False, time="2 min"),
        TrackingStep(key="packed", label="Order packed", completed=True, current=False, time="6 min"),
        TrackingStep(
            key="out",
            label="Out for delivery",
            completed=out,
            current=not delivered,
            time="Now" if not delivered else "En route",
        ),
        TrackingStep(
            key="delivered",
            label="Delivered",
            completed=delivered,
            current=delivered,
            time="Done" if delivered else None,
        ),
    ]

    return Tracking(
        order_id=order_id,
        status=status,
        eta_label="Arriving in 12–18 min" if not delivered else "Delivered",
        partner_name=settings.partner_name,
        partner_rating=settings.partner_rating,
        partner_phone=settings.partner_phone,
        pharmacy_name=settings.pharmacy_name,
        steps=steps,
    )
