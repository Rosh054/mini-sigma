import re
import uuid

import sqlparse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.user import User


def user_schema_name(user_id: int) -> str:
    return f"u_{user_id}"


def ensure_user_schema(db: Session, user_id: int) -> str:
    schema = user_schema_name(user_id)
    db.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema}"'))
    db.commit()
    return schema


def dataset_table_name(user_id: int, dataset_slug: str) -> str:
    return f"{user_schema_name(user_id)}.ds_{dataset_slug}"


def new_dataset_slug() -> str:
    return uuid.uuid4().hex[:12]


def qualified_table(schema: str, table: str) -> str:
    return f'"{schema}"."{table}"'


def list_user_tables(db: Session, user: User) -> list[str]:
    schema = user_schema_name(user.id)
    rows = db.execute(
        text(
            """
            SELECT table_name FROM information_schema.tables
            WHERE table_schema = :schema AND table_type = 'BASE TABLE'
            """
        ),
        {"schema": schema},
    ).fetchall()
    return [f"{schema}.{row[0]}" for row in rows]


def sanitize_identifier(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", name.strip().lower())
    if not cleaned or cleaned[0].isdigit():
        cleaned = f"col_{cleaned}"
    return cleaned[:63]
