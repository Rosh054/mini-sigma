import json
from typing import Any

import pandas as pd
from sqlalchemy.orm import Session

from app.models.dashboard import Dashboard
from app.models.user import User
from app.services.query_engine import execute_query


def list_dashboards(db: Session, user: User) -> list[Dashboard]:
    return (
        db.query(Dashboard).filter(Dashboard.user_id == user.id).order_by(Dashboard.updated_at.desc()).all()
    )


def get_dashboard(db: Session, user: User, dashboard_id: int) -> Dashboard | None:
    return db.query(Dashboard).filter(Dashboard.user_id == user.id, Dashboard.id == dashboard_id).first()


def create_dashboard(
    db: Session,
    user: User,
    name: str,
    description: str | None = None,
    widgets: list[dict[str, Any]] | None = None,
    filters: list[dict[str, Any]] | None = None,
) -> Dashboard:
    dashboard = Dashboard(
        user_id=user.id,
        name=name,
        description=description,
        widgets_json=json.dumps(widgets or []),
        filters_json=json.dumps(filters or []),
    )
    db.add(dashboard)
    db.commit()
    db.refresh(dashboard)
    return dashboard


def update_dashboard(
    db: Session,
    user: User,
    dashboard_id: int,
    name: str | None = None,
    description: str | None = None,
    widgets: list[dict[str, Any]] | None = None,
    filters: list[dict[str, Any]] | None = None,
) -> Dashboard:
    dashboard = get_dashboard(db, user, dashboard_id)
    if not dashboard:
        raise ValueError("Dashboard not found")
    if name is not None:
        dashboard.name = name
    if description is not None:
        dashboard.description = description
    if widgets is not None:
        dashboard.widgets_json = json.dumps(widgets)
    if filters is not None:
        dashboard.filters_json = json.dumps(filters)
    db.commit()
    db.refresh(dashboard)
    return dashboard


def delete_dashboard(db: Session, user: User, dashboard_id: int) -> None:
    dashboard = get_dashboard(db, user, dashboard_id)
    if not dashboard:
        raise ValueError("Dashboard not found")
    db.delete(dashboard)
    db.commit()


def run_dashboard(db: Session, user: User, dashboard_id: int) -> dict[str, Any]:
    dashboard = get_dashboard(db, user, dashboard_id)
    if not dashboard:
        raise ValueError("Dashboard not found")
    widgets = json.loads(dashboard.widgets_json)
    filters = json.loads(dashboard.filters_json)
    results = []
    for widget in widgets:
        sql = widget.get("sql")
        widget_filters = widget.get("filters", []) + filters
        if not sql:
            results.append({"widget": widget, "error": "Missing SQL"})
            continue
        try:
            data = execute_query(db, user, sql, widget_filters)
            results.append({"widget": widget, "data": data})
        except ValueError as exc:
            results.append({"widget": widget, "error": str(exc)})
    return {"dashboard_id": dashboard_id, "name": dashboard.name, "widgets": results}
