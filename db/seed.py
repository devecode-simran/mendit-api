from sqlalchemy.orm import Session

from config import settings
from data import CATEGORIES, MEDICINES, SEED_ORDERS, SEED_PRESCRIPTIONS
from db.orm import CategoryRow, CounterRow, MedicineRow, OrderItemRow, OrderRow, PrescriptionRow, UserRow
from security import hash_password


def _order_row(payload: dict) -> OrderRow:
    address = payload.get("address") or {}
    order = OrderRow(
        id=payload["id"],
        user_id=payload.get("user_id"),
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
    _ensure_demo_users(session)

    for order in SEED_ORDERS:
        if session.get(OrderRow, order["id"]) is None:
            session.add(_order_row({**order, "user_id": "user-aditi"}))

    for rx in SEED_PRESCRIPTIONS:
        if session.get(PrescriptionRow, rx["id"]) is None:
            session.add(PrescriptionRow(**rx))

    counter = session.get(CounterRow, "order_seq")
    if counter is None:
        seeded_max = 0
        for order in SEED_ORDERS:
            try:
                seeded_max = max(seeded_max, int(str(order["id"]).rsplit("-", 1)[-1]))
            except ValueError:
                pass
        session.add(CounterRow(name="order_seq", value=max(settings.order_seq_start, seeded_max)))

    if session.get(CounterRow, "user_seq") is None:
        session.add(CounterRow(name="user_seq", value=1002))

    session.commit()


def _ensure_demo_users(session: Session) -> None:
    password_hash = hash_password(settings.demo_password)
    demos = [
        {
            "id": "user-aditi",
            "name": "Aditi Sharma",
            "email": "aditi.sharma@email.com",
            "phone": "+91 98450 22110",
            "password_hash": password_hash,
            "role": "customer",
        },
        {
            "id": "user-admin",
            "name": "MediDash Ops",
            "email": "ops@medidash.demo",
            "phone": "+91 90000 10420",
            "password_hash": password_hash,
            "role": "admin",
        },
    ]
    for payload in demos:
        existing = session.get(UserRow, payload["id"])
        if existing is None:
            session.add(UserRow(**payload))
        else:
            existing.password_hash = password_hash
            existing.role = payload["role"]
