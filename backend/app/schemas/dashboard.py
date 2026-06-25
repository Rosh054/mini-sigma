from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.query import FilterSpec


class WidgetSpec(BaseModel):
    id: str
    title: str
    type: str = Field(default="table", pattern="^(table|bar|line|metric)$")
    sql: str
    x_field: str | None = None
    y_field: str | None = None
    filters: list[FilterSpec] = Field(default_factory=list)


class DashboardCreate(BaseModel):
    name: str
    description: str | None = None
    widgets: list[WidgetSpec] = Field(default_factory=list)
    filters: list[FilterSpec] = Field(default_factory=list)


class DashboardUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    widgets: list[WidgetSpec] | None = None
    filters: list[FilterSpec] | None = None


class DashboardResponse(BaseModel):
    id: int
    name: str
    description: str | None
    widgets_json: str
    filters_json: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
