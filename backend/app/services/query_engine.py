import json
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.models.user import User
from app.services.cache_service import cache_service
from app.services.csv_upload_service import list_datasets
from app.services.sql_validator import ensure_tables_allowed, extract_table_references, validate_readonly_sql


def _apply_filters(sql: str, filters: list[dict[str, Any]] | None) -> str:
    if not filters:
        return sql
    clauses = []
    for f in filters:
        column = f.get("column")
        op = f.get("operator", "eq")
        value = f.get("value")
        if not column:
            continue
        col = f'"{column}"' if not column.startswith('"') else column
        if op == "eq":
            clauses.append(f"{col} = :f_{column}")
        elif op == "neq":
            clauses.append(f"{col} <> :f_{column}")
        elif op == "gt":
            clauses.append(f"{col} > :f_{column}")
        elif op == "lt":
            clauses.append(f"{col} < :f_{column}")
        elif op == "contains":
            clauses.append(f"CAST({col} AS TEXT) ILIKE :f_{column}")
            value = f"%{value}%"
        elif op == "in" and isinstance(value, list):
            placeholders = ", ".join(f":f_{column}_{i}" for i in range(len(value)))
            clauses.append(f"{col} IN ({placeholders})")
        f["_resolved_value"] = value
    if not clauses:
        return sql
    where = " AND ".join(clauses)
    lowered = sql.lower()
    if " where " in lowered:
        return f"{sql} AND {where}"
    return f"{sql} WHERE {where}"


def _filter_params(filters: list[dict[str, Any]] | None) -> dict[str, Any]:
    params: dict[str, Any] = {}
    if not filters:
        return params
    for f in filters:
        column = f.get("column")
        if not column:
            continue
        op = f.get("operator", "eq")
        value = f.get("_resolved_value", f.get("value"))
        if op == "in" and isinstance(value, list):
            for i, item in enumerate(value):
                params[f"f_{column}_{i}"] = item
        else:
            params[f"f_{column}"] = value
    return params


def get_allowed_tables(db: Session, user: User) -> set[str]:
    tables = {d.table_name.lower() for d in list_datasets(db, user)}
    from app.models.materialized_view import MaterializedViewRecord

    mvs = db.query(MaterializedViewRecord).filter(MaterializedViewRecord.user_id == user.id).all()
    tables.update(mv.view_name.lower() for mv in mvs)
    return tables


def execute_query(
    db: Session,
    user: User,
    sql: str,
    filters: list[dict[str, Any]] | None = None,
    use_cache: bool = True,
    limit: int | None = None,
) -> dict[str, Any]:
    validated = validate_readonly_sql(sql)
    allowed = get_allowed_tables(db, user)
    refs = extract_table_references(validated)
    if refs:
        ensure_tables_allowed(refs, allowed)

    if use_cache:
        cached = cache_service.get_query_result(user.id, validated, filters)
        if cached:
            cached["cache_hit"] = True
            return cached

    final_sql = _apply_filters(validated, filters)
    row_limit = min(limit or settings.max_query_rows, settings.max_query_rows)
    wrapped = f"SELECT * FROM ({final_sql}) AS q LIMIT {row_limit}"

    result = db.execute(text(wrapped), _filter_params(filters))
    columns = list(result.keys())
    rows = [dict(zip(columns, row)) for row in result.fetchall()]

    payload = {
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "cache_hit": False,
        "sql": validated,
    }
    if use_cache:
        cache_service.set_query_result(user.id, validated, payload, filters)
    return payload
