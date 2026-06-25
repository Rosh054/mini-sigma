from typing import Any

from pydantic import BaseModel, Field

from app.schemas.query import FilterSpec


class PivotRequest(BaseModel):
    sql: str | None = None
    dataset_id: int | None = None
    row_field: str
    column_field: str
    value_field: str
    agg: str = Field(default="sum", pattern="^(sum|avg|mean|count|min|max)$")
    filters: list[FilterSpec] = Field(default_factory=list)


class PivotResponse(BaseModel):
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    aggregation: str
