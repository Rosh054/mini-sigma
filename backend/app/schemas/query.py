from typing import Any

from pydantic import BaseModel, Field


class FilterSpec(BaseModel):
    column: str
    operator: str = Field(default="eq", pattern="^(eq|neq|gt|lt|contains|in)$")
    value: Any


class QueryRequest(BaseModel):
    sql: str
    filters: list[FilterSpec] = Field(default_factory=list)
    use_cache: bool = True
    limit: int | None = Field(default=None, le=10000)


class QueryResponse(BaseModel):
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    cache_hit: bool
    sql: str
