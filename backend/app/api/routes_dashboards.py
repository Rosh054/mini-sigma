from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.dashboard import DashboardCreate, DashboardResponse, DashboardUpdate
from app.services.dashboard_service import (
    create_dashboard,
    delete_dashboard,
    get_dashboard,
    list_dashboards,
    run_dashboard,
    update_dashboard,
)

router = APIRouter(prefix="/api/dashboards", tags=["dashboards"])


@router.get("", response_model=list[DashboardResponse])
def get_dashboards(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list_dashboards(db, user)


@router.post("", response_model=DashboardResponse, status_code=status.HTTP_201_CREATED)
def create_dashboard_route(
    payload: DashboardCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return create_dashboard(
        db,
        user,
        payload.name,
        payload.description,
        [w.model_dump() for w in payload.widgets],
        [f.model_dump() for f in payload.filters],
    )


@router.get("/{dashboard_id}", response_model=DashboardResponse)
def get_dashboard_route(
    dashboard_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    dashboard = get_dashboard(db, user, dashboard_id)
    if not dashboard:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dashboard not found")
    return dashboard


@router.put("/{dashboard_id}", response_model=DashboardResponse)
def update_dashboard_route(
    dashboard_id: int,
    payload: DashboardUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return update_dashboard(
            db,
            user,
            dashboard_id,
            payload.name,
            payload.description,
            [w.model_dump() for w in payload.widgets] if payload.widgets is not None else None,
            [f.model_dump() for f in payload.filters] if payload.filters is not None else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.delete("/{dashboard_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dashboard_route(
    dashboard_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    try:
        delete_dashboard(db, user, dashboard_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("/{dashboard_id}/run")
def run_dashboard_route(
    dashboard_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    try:
        return run_dashboard(db, user, dashboard_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
