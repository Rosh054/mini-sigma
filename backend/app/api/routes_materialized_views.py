from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.materialized_view import MaterializedViewCreate, MaterializedViewResponse
from app.services.materialized_view_service import (
    create_materialized_view,
    delete_materialized_view,
    list_materialized_views,
    refresh_materialized_view,
)

router = APIRouter(prefix="/api/materialized-views", tags=["materialized-views"])


@router.get("", response_model=list[MaterializedViewResponse])
def get_materialized_views(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list_materialized_views(db, user)


@router.post("", response_model=MaterializedViewResponse, status_code=status.HTTP_201_CREATED)
def create_mv(
    payload: MaterializedViewCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return create_materialized_view(db, user, payload.name, payload.sql)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.post("/{view_id}/refresh", response_model=MaterializedViewResponse)
def refresh_mv(
    view_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    try:
        return refresh_materialized_view(db, user, view_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.delete("/{view_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mv(
    view_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    try:
        delete_materialized_view(db, user, view_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
