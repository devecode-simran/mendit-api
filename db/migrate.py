from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


def ensure_columns(engine: Engine) -> None:
    """Add columns introduced after the first SQLite file was created."""
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    alters: list[tuple[str, str, str]] = [
        ("orders", "user_id", "VARCHAR(40)"),
        ("prescriptions", "user_id", "VARCHAR(40)"),
    ]
    with engine.begin() as conn:
        for table, column, ddl in alters:
            if table not in tables:
                continue
            cols = {item["name"] for item in inspector.get_columns(table)}
            if column not in cols:
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}"))
