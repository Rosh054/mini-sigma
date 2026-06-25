from datetime import datetime

from pydantic import BaseModel, Field


class DatasetResponse(BaseModel):
    id: int
    name: str
    table_name: str
    schema_json: str
    row_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class DatasetUploadResponse(BaseModel):
    dataset: DatasetResponse
    message: str = "CSV uploaded and table created"
