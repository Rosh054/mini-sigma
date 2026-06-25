from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.query import QueryRequest, QueryResponse
from app.services.query_engine import execute_query

router = APIRouter(prefix="/api/query", tags=["query"])


@router.post("/execute", response_model=QueryResponse)
def run_query(
    payload: QueryRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        result = execute_query(
            db,
            user,
            payload.sql,
            filters=[f.model_dump() for f in payload.filters],
            use_cache=payload.use_cache,
            limit=payload.limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return result
