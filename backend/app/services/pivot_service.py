from typing import Any

import pandas as pd
from sqlalchemy.orm import Session

from app.models.user import User
from app.services.csv_upload_service import get_dataset
from app.services.query_engine import execute_query


AGG_MAP = {
    "sum": "sum",
    "avg": "mean",
    "mean": "mean",
    "count": "count",
    "min": "min",
    "max": "max",
}


def build_pivot(
    db: Session,
    user: User,
    *,
    sql: str | None = None,
    dataset_id: int | None = None,
    row_field: str,
    column_field: str,
    value_field: str,
    agg: str = "sum",
    filters: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    if not sql and not dataset_id:
        raise ValueError("Provide sql or dataset_id")
    if dataset_id:
        dataset = get_dataset(db, user, dataset_id)
        if not dataset:
            raise ValueError("Dataset not found")
        sql = f'SELECT * FROM {dataset.table_name}'

    result = execute_query(db, user, sql, filters=filters, use_cache=True)
    df = pd.DataFrame(result["rows"])
    if df.empty:
        return {"columns": [], "rows": [], "row_count": 0}

    for field in (row_field, column_field, value_field):
        if field not in df.columns:
            raise ValueError(f"Column not found: {field}")

    aggfunc = AGG_MAP.get(agg.lower(), "sum")
    pivot = pd.pivot_table(
        df,
        index=row_field,
        columns=column_field,
        values=value_field,
        aggfunc=aggfunc,
        fill_value=0,
    )
    pivot = pivot.reset_index()
    columns = [str(c) for c in pivot.columns]
    rows = pivot.to_dict(orient="records")
    return {"columns": columns, "rows": rows, "row_count": len(rows), "aggregation": aggfunc}
