from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models.materialized_view import MaterializedViewRecord
from app.models.user import User
from app.services.cache_service import cache_service
from app.services.sql_validator import validate_readonly_sql
from app.services.user_schema import ensure_user_schema, new_dataset_slug, qualified_table


def create_materialized_view(db: Session, user: User, name: str, sql: str) -> MaterializedViewRecord:
    validated = validate_readonly_sql(sql)
    schema = ensure_user_schema(db, user.id)
    slug = new_dataset_slug()
    view_table = f"mv_{slug}"
    view_name = f"{schema}.{view_table}"

    db.execute(
        text(
            f'CREATE MATERIALIZED VIEW {qualified_table(schema, view_table)} AS {validated} WITH DATA'
        )
    )
    db.commit()

    record = MaterializedViewRecord(
        user_id=user.id,
        name=name,
        view_name=view_name,
        sql_query=validated,
        last_refreshed_at=datetime.utcnow(),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    cache_service.invalidate_user(user.id)
    return record


def list_materialized_views(db: Session, user: User) -> list[MaterializedViewRecord]:
    return (
        db.query(MaterializedViewRecord)
        .filter(MaterializedViewRecord.user_id == user.id)
        .order_by(MaterializedViewRecord.created_at.desc())
        .all()
    )


def refresh_materialized_view(db: Session, user: User, view_id: int) -> MaterializedViewRecord:
    record = (
        db.query(MaterializedViewRecord)
        .filter(MaterializedViewRecord.user_id == user.id, MaterializedViewRecord.id == view_id)
        .first()
    )
    if not record:
        raise ValueError("Materialized view not found")
    schema, table = record.view_name.split(".", 1)
    db.execute(text(f"REFRESH MATERIALIZED VIEW {qualified_table(schema, table)}"))
    record.last_refreshed_at = datetime.utcnow()
    db.commit()
    db.refresh(record)
    cache_service.invalidate_user(user.id)
    return record


def delete_materialized_view(db: Session, user: User, view_id: int) -> None:
    record = (
        db.query(MaterializedViewRecord)
        .filter(MaterializedViewRecord.user_id == user.id, MaterializedViewRecord.id == view_id)
        .first()
    )
    if not record:
        raise ValueError("Materialized view not found")
    schema, table = record.view_name.split(".", 1)
    db.execute(text(f"DROP MATERIALIZED VIEW IF EXISTS {qualified_table(schema, table)}"))
    db.delete(record)
    db.commit()
    cache_service.invalidate_user(user.id)
