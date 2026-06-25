from datetime import datetime

from pydantic import BaseModel


class MaterializedViewCreate(BaseModel):
    name: str
    sql: str


class MaterializedViewResponse(BaseModel):
    id: int
    name: str
    view_name: str
    sql_query: str
    last_refreshed_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True
