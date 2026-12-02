import json
from datetime import datetime, timezone

from models import ProductMetrics


def compute_product_metrics(events: list[dict]) -> ProductMetrics:
    def count(name: str) -> int:
        return sum(1 for event in events if event["name"] == name)

    def props(event: dict) -> dict:
        raw = event.get("props") or "{}"
        if isinstance(raw, dict):
            return raw
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {}

    adds = count("add_to_cart")
    checkouts = count("begin_checkout")
    purchases = [event for event in events if event["name"] == "purchase"]
    gmv = sum(float(props(event).get("total") or 0) for event in purchases)
    rx_opens = count("rx_modal_open")
    rx_completed = count("rx_completed")
    unlocks = [event for event in events if event["name"] == "fd_unlock"]
    fd_orders = sum(1 for event in purchases if props(event).get("freeDelivery"))
    purchase_n = len(purchases)

    return ProductMetrics(
        adds=adds,
        checkouts=checkouts,
        purchases=purchase_n,
        cart_conversion=0 if adds == 0 else purchase_n / adds,
        checkout_conversion=0 if checkouts == 0 else purchase_n / checkouts,
        rx_opens=rx_opens,
        rx_completed=rx_completed,
        rx_abandon=count("rx_abandon"),
        rx_dropoff=0 if rx_opens == 0 else 1 - rx_completed / rx_opens,
        aov=0 if purchase_n == 0 else gmv / purchase_n,
        gmv=round(gmv, 2),
        fd_nudges=count("fd_nudge"),
        fd_unlocks=len(unlocks),
        fd_uplift=round(sum(float(props(event).get("extra") or 0) for event in unlocks), 2),
        fd_share=0 if purchase_n == 0 else fd_orders / purchase_n,
        event_count=len(events),
    )


def stamp_event(payload: dict, user_id: str | None) -> dict:
    return {
        "name": payload["name"],
        "user_id": user_id,
        "props": json.dumps(payload.get("props") or {}),
        "created_at": payload.get("created_at")
        or datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
