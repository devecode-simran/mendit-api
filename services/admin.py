from models import AdminStats
from store import store


def get_stats() -> AdminStats:
    orders = store.list_orders()
    prescriptions = store.list_prescriptions()
    revenue = sum(o["total"] for o in orders)
    active = sum(1 for o in orders if o["status"] != "Delivered")
    pending_rx = sum(1 for p in prescriptions if p["status"] in ("uploaded", "pending"))
    return AdminStats(
        total_orders=len(orders),
        revenue=round(revenue, 2),
        active_deliveries=active,
        pending_prescriptions=pending_rx,
    )
