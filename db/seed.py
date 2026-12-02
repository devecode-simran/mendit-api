from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config import settings
from data import CATEGORIES, MEDICINES, SEED_ORDERS, SEED_PRESCRIPTIONS
from db.orm import CategoryRow, CounterRow, MedicineRow, OrderItemRow, OrderRow, PrescriptionRow


def _order_row(payload: dict) -> OrderRow:
    address = payload.get("address") or {}
    order = OrderRow(
        id=payload["id"],
        subtotal=payload["subtotal"],
        delivery_fee=payload["delivery_fee"],
        discount=payload["discount"],
        total=payload["total"],
        payment_method=payload["payment_method"],
        address_label=address.get("label", "Home"),
        address_line=address.get("line", ""),
        address_city=address.get("city", ""),
        address_pincode=address.get("pincode", ""),
        status=payload["status"],
        created_at=payload["created_at"],
        eta_minutes=payload["eta_minutes"],
        prescription_id=payload.get("prescription_id"),
    )
    order.items = [
        OrderItemRow(
            medicine_id=item["medicine_id"],
            name=item["name"],
            quantity=item["quantity"],
            price=item["price"],
            prescription_required=item["prescription_required"],
        )
        for item in payload.get("items", [])
    ]
    return order


def _upsert_catalogue(session: Session) -> None:
    for item in MEDICINES:
        existing = session.get(MedicineRow, item["id"])
        if existing is None:
            session.add(MedicineRow(**item))
        else:
            for key, value in item.items():
                setattr(existing, key, value)

    for cat in CATEGORIES:
        payload = {
            "id": cat["id"],
            "name": cat["name"],
            "slug": cat["slug"],
            "description": cat["description"],
            "icon": cat["icon"],
        }
        existing = session.get(CategoryRow, cat["id"])
        if existing is None:
            session.add(CategoryRow(**payload))
        else:
            for key, value in payload.items():
                if key != "id":
                    setattr(existing, key, value)


def seed_if_empty(session: Session) -> None:
    _upsert_catalogue(session)

    order_count = session.scalar(select(func.count()).select_from(OrderRow)) or 0
    if order_count == 0:
        session.add_all([_order_row(order) for order in SEED_ORDERS])

    rx_count = session.scalar(select(func.count()).select_from(PrescriptionRow)) or 0
    if rx_count == 0:
        session.add_all([PrescriptionRow(**rx) for rx in SEED_PRESCRIPTIONS])

    counter = session.get(CounterRow, "order_seq")
    if counter is None:
        seeded_max = 0
        for order in SEED_ORDERS:
            try:
                seeded_max = max(seeded_max, int(str(order["id"]).rsplit("-", 1)[-1]))
            except ValueError:
                pass
        session.add(CounterRow(name="order_seq", value=max(settings.order_seq_start, seeded_max)))

    session.commit()
