from datetime import datetime

from models import AdminStats
from store import store


def _weekday(iso: str) -> int:
    try:
        return datetime.fromisoformat(iso.replace("Z", "")).weekday()
    except ValueError:
        return 0


def get_stats() -> AdminStats:
    orders = store.list_orders(admin=True)
    prescriptions = store.list_prescriptions()
    revenue = sum(o["total"] for o in orders)
    delivered = sum(1 for o in orders if o["status"] == "Delivered")
    active = len(orders) - delivered
    pending_rx = sum(1 for p in prescriptions if p["status"] in ("uploaded", "pending"))
    weekly = [0, 0, 0, 0, 0, 0, 0]
    for order in orders:
        weekly[_weekday(str(order.get("created_at") or ""))] += 1
    return AdminStats(
        total_orders=len(orders),
        revenue=round(revenue, 2),
        active_deliveries=active,
        pending_prescriptions=pending_rx,
        customers=store.user_count(),
        weekly_volume=weekly,
        delivered_share=0 if not orders else round(delivered / len(orders), 4),
    )
