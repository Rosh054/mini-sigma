from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.pivot import PivotRequest, PivotResponse
from app.services.pivot_service import build_pivot

router = APIRouter(prefix="/api/pivot", tags=["pivot"])


@router.post("/build", response_model=PivotResponse)
def pivot(
    payload: PivotRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return build_pivot(
            db,
            user,
            sql=payload.sql,
            dataset_id=payload.dataset_id,
            row_field=payload.row_field,
            column_field=payload.column_field,
            value_field=payload.value_field,
            agg=payload.agg,
            filters=[f.model_dump() for f in payload.filters],
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
