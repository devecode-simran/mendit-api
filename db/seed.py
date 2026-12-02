from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config import settings
from data import CATEGORIES, MEDICINES, SEED_ADDRESSES, SEED_ANALYTICS, SEED_ORDERS, SEED_PRESCRIPTIONS
from db.orm import (
    AddressRow,
    AnalyticsEventRow,
    CategoryRow,
    CounterRow,
    MedicineRow,
    OrderItemRow,
    OrderRow,
    PaymentRow,
    PrescriptionRow,
    UserRow,
)
from security import hash_password


def payment_status(method: str, order_status: str) -> str:
    if method == "cod":
        return "collected" if order_status == "Delivered" else "pending"
    return "captured"


def _payment_row(order: dict) -> PaymentRow:
    method = order["payment_method"]
    return PaymentRow(
        id=f"pay-{order['id']}",
        order_id=order["id"],
        user_id=order.get("user_id"),
        method=method,
        status=payment_status(method, order.get("status") or ""),
        amount=order["total"],
        reference=f"{method.upper()}-{str(order['id'])[-4:]}",
        created_at=order["created_at"],
    )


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
        payload = {**order, "user_id": order.get("user_id") or "user-aditi"}
        if session.get(OrderRow, payload["id"]) is None:
            row = _order_row(payload)
            row.payment = _payment_row(payload)
            session.add(row)
        elif session.get(PaymentRow, f"pay-{payload['id']}") is None:
            session.add(_payment_row(payload))

    for rx in SEED_PRESCRIPTIONS:
        if session.get(PrescriptionRow, rx["id"]) is None:
            session.add(PrescriptionRow(**rx))

    for address in SEED_ADDRESSES:
        if session.get(AddressRow, address["id"]) is None:
            session.add(AddressRow(**address))

    if (session.scalar(select(func.count()).select_from(AnalyticsEventRow)) or 0) == 0:
        session.add_all([AnalyticsEventRow(**event) for event in SEED_ANALYTICS])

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
        session.add(CounterRow(name="user_seq", value=1003))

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
        {
            "id": "user-kiran",
            "name": "Kiran Rao",
            "email": "kiran.rao@email.com",
            "phone": "+91 98860 44120",
            "password_hash": password_hash,
            "role": "customer",
        },
    ]
    for payload in demos:
        existing = session.get(UserRow, payload["id"])
        if existing is None:
            session.add(UserRow(**payload))
        else:
            existing.password_hash = password_hash
            existing.role = payload["role"]
