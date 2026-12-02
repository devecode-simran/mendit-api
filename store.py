from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from db.migrate import ensure_columns
from db.orm import (
    AddressRow,
    AnalyticsEventRow,
    Base,
    CategoryRow,
    CounterRow,
    MedicineRow,
    OrderRow,
    PaymentRow,
    PrescriptionRow,
    UserRow,
)
from db.seed import _order_row, _payment_row, seed_if_empty
from db.session import get_engine, session_scope
from errors import AppError


class DatabaseStore:
    """SQLite/Postgres-backed store. Same shape as the old in-memory API."""

    def __init__(self) -> None:
        self._ready = False

    def ensure_ready(self) -> None:
        if not self._ready:
            self.init()

    def init(self) -> None:
        engine = get_engine()
        Base.metadata.create_all(engine)
        ensure_columns(engine)
        with session_scope() as session:
            seed_if_empty(session)
        self._ready = True

    def reset(self) -> None:
        engine = get_engine()
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        with session_scope() as session:
            seed_if_empty(session)
        self._ready = True

    def get_user(self, user_id: str) -> dict | None:
        with session_scope() as session:
            row = session.get(UserRow, user_id)
            return row.to_public() if row else None

    def get_user_by_email(self, email: str) -> dict | None:
        with session_scope() as session:
            row = session.scalars(select(UserRow).where(UserRow.email == email.lower())).first()
            if not row:
                return None
            data = row.to_public()
            data["password_hash"] = row.password_hash
            return data

    def create_user(self, payload: dict) -> dict:
        with session_scope() as session:
            row = UserRow(**payload)
            session.add(row)
            session.commit()
            return row.to_public()

    def next_user_seq(self) -> int:
        with session_scope() as session:
            counter = session.get(CounterRow, "user_seq")
            if counter is None:
                counter = CounterRow(name="user_seq", value=1000)
                session.add(counter)
            counter.value += 1
            session.commit()
            return counter.value

    def user_count(self) -> int:
        with session_scope() as session:
            return int(session.scalar(select(func.count()).select_from(UserRow)) or 0)

    def list_medicines(self) -> list[dict]:
        with session_scope() as session:
            rows = session.scalars(select(MedicineRow)).all()
            return [row.to_dict() for row in rows]

    def get_medicine(self, med_id: str) -> dict | None:
        with session_scope() as session:
            row = session.get(MedicineRow, med_id)
            return row.to_dict() if row else None

    def list_categories(self) -> list[dict]:
        with session_scope() as session:
            cats = session.scalars(select(CategoryRow)).all()
            medicines = session.scalars(select(MedicineRow.category)).all()
            counts: dict[str, int] = {}
            for category in medicines:
                counts[category] = counts.get(category, 0) + 1
            return [cat.to_dict(counts.get(cat.slug, 0)) for cat in cats]

    def next_order_id(self, day: str) -> str:
        with session_scope() as session:
            counter = session.get(CounterRow, "order_seq")
            if counter is None:
                counter = CounterRow(name="order_seq", value=1041)
                session.add(counter)
            counter.value += 1
            order_id = f"MD-{day}-{counter.value}"
            session.commit()
            return order_id

    def add_order(self, order: dict) -> None:
        with session_scope() as session:
            for item in order["items"]:
                med = session.get(MedicineRow, item["medicine_id"])
                if med is None:
                    raise AppError(f"Medicine {item['medicine_id']} not found", 404)
                if med.stock < item["quantity"]:
                    raise AppError(f"{med.name} is out of stock", 400)
                med.stock -= item["quantity"]
            row = _order_row(order)
            row.payment = _payment_row(order)
            session.add(row)
            session.commit()

    def get_order(self, order_id: str) -> dict | None:
        with session_scope() as session:
            row = session.scalars(
                select(OrderRow)
                .options(joinedload(OrderRow.items), joinedload(OrderRow.payment))
                .where(OrderRow.id == order_id)
            ).unique().one_or_none()
            return row.to_dict() if row else None

    def list_orders(self, user_id: str | None = None, admin: bool = False) -> list[dict]:
        with session_scope() as session:
            stmt = (
                select(OrderRow)
                .options(joinedload(OrderRow.items), joinedload(OrderRow.payment))
                .order_by(OrderRow.created_at.desc())
            )
            if not admin:
                stmt = stmt.where(OrderRow.user_id == user_id)
            rows = session.scalars(stmt).unique().all()
            return [row.to_dict() for row in rows]

    def add_analytics_events(self, events: list[dict]) -> None:
        if not events:
            return
        with session_scope() as session:
            session.add_all([AnalyticsEventRow(**event) for event in events])
            session.commit()

    def list_analytics_events(self) -> list[dict]:
        with session_scope() as session:
            rows = session.scalars(select(AnalyticsEventRow).order_by(AnalyticsEventRow.created_at.asc())).all()
            return [row.to_dict() for row in rows]

    def add_prescription(self, rx: dict) -> None:
        with session_scope() as session:
            session.add(PrescriptionRow(**rx))
            session.commit()

    def list_prescriptions(self) -> list[dict]:
        with session_scope() as session:
            rows = session.scalars(select(PrescriptionRow).order_by(PrescriptionRow.uploaded_at.desc())).all()
            return [row.to_dict() for row in rows]

    def prescription_count(self) -> int:
        with session_scope() as session:
            return int(session.scalar(select(func.count()).select_from(PrescriptionRow)) or 0)

    def list_addresses(self, user_id: str) -> list[dict]:
        with session_scope() as session:
            rows = session.scalars(select(AddressRow).where(AddressRow.user_id == user_id)).all()
            return [row.to_dict() for row in rows]

    def list_payments(self, user_id: str | None = None, admin: bool = False) -> list[dict]:
        with session_scope() as session:
            stmt = select(PaymentRow).order_by(PaymentRow.created_at.desc())
            if not admin:
                stmt = stmt.where(PaymentRow.user_id == user_id)
            return [row.to_dict() for row in session.scalars(stmt).all()]


store = DatabaseStore()
