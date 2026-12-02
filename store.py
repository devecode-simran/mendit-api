from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from db.orm import Base, CategoryRow, CounterRow, MedicineRow, OrderRow, PrescriptionRow
from db.seed import _order_row, seed_if_empty
from db.session import get_engine, session_scope
from errors import AppError


class DatabaseStore:
    """SQLite/Postgres-backed store. Same shape as the old in-memory API."""

    def init(self) -> None:
        engine = get_engine()
        Base.metadata.create_all(engine)
        with session_scope() as session:
            seed_if_empty(session)

    def reset(self) -> None:
        engine = get_engine()
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        with session_scope() as session:
            seed_if_empty(session)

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
            session.add(_order_row(order))
            session.commit()

    def get_order(self, order_id: str) -> dict | None:
        with session_scope() as session:
            row = session.scalars(
                select(OrderRow).options(joinedload(OrderRow.items)).where(OrderRow.id == order_id)
            ).unique().one_or_none()
            return row.to_dict() if row else None

    def list_orders(self) -> list[dict]:
        with session_scope() as session:
            rows = session.scalars(
                select(OrderRow).options(joinedload(OrderRow.items)).order_by(OrderRow.created_at.desc())
            ).unique().all()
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


store = DatabaseStore()
