import json
import os
from typing import Any

import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.models.dataset import Dataset
from app.models.user import User
from app.services.cache_service import cache_service
from app.services.sql_validator import ensure_tables_allowed, extract_table_references, validate_readonly_sql
from app.services.user_schema import ensure_user_schema, new_dataset_slug, qualified_table, sanitize_identifier


def _pandas_dtype_to_sql(dtype) -> str:
    if pd.api.types.is_integer_dtype(dtype):
        return "BIGINT"
    if pd.api.types.is_float_dtype(dtype):
        return "DOUBLE PRECISION"
    if pd.api.types.is_bool_dtype(dtype):
        return "BOOLEAN"
    return "TEXT"


def upload_csv_dataset(
    db: Session, user: User, name: str, file_path: str, original_filename: str
) -> Dataset:
    if not os.path.exists(file_path):
        raise ValueError("Uploaded file not found")

    df = pd.read_csv(file_path)
    if df.empty:
        raise ValueError("CSV file has no rows")

    schema = ensure_user_schema(db, user.id)
    slug = new_dataset_slug()
    table = f"ds_{slug}"
    full_name = f"{schema}.{table}"

    columns = []
    rename_map = {}
    for col in df.columns:
        safe = sanitize_identifier(str(col))
        base = safe
        i = 1
        while safe in rename_map.values():
            safe = f"{base}_{i}"
            i += 1
        rename_map[col] = safe
        columns.append((safe, _pandas_dtype_to_sql(df[col].dtype)))

    df = df.rename(columns=rename_map)

    col_defs = ", ".join(f'"{c}" {t}' for c, t in columns)
    db.execute(text(f'CREATE TABLE {qualified_table(schema, table)} ({col_defs})'))
    db.commit()

    rows = df.where(pd.notnull(df), None).to_dict(orient="records")
    if rows:
        col_names = [c for c, _ in columns]
        placeholders = ", ".join(f":{c}" for c in col_names)
        quoted_cols = ", ".join(f'"{c}"' for c in col_names)
        insert_sql = (
            f"INSERT INTO {qualified_table(schema, table)} ({quoted_cols}) VALUES ({placeholders})"
        )
        db.execute(text(insert_sql), rows)
        db.commit()

    schema_json = json.dumps([{"name": c, "type": t} for c, t in columns])
    dataset = Dataset(
        user_id=user.id,
        name=name or original_filename.rsplit(".", 1)[0],
        table_name=full_name,
        schema_json=schema_json,
        row_count=len(df),
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    cache_service.invalidate_user(user.id)
    return dataset


def list_datasets(db: Session, user: User) -> list[Dataset]:
    return db.query(Dataset).filter(Dataset.user_id == user.id).order_by(Dataset.created_at.desc()).all()


def get_dataset(db: Session, user: User, dataset_id: int) -> Dataset | None:
    return db.query(Dataset).filter(Dataset.user_id == user.id, Dataset.id == dataset_id).first()


def delete_dataset(db: Session, user: User, dataset_id: int) -> None:
    dataset = get_dataset(db, user, dataset_id)
    if not dataset:
        raise ValueError("Dataset not found")
    schema, table = dataset.table_name.split(".", 1)
    db.execute(text(f'DROP TABLE IF EXISTS {qualified_table(schema, table)}'))
    db.delete(dataset)
    db.commit()
    cache_service.invalidate_user(user.id)
