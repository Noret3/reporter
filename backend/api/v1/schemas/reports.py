from datetime import datetime

from pydantic import BaseModel, Field


class ReportDeleteRequest(BaseModel):
    ids: list[int] = Field(min_length=1)


class ReportResponse(BaseModel):
    id: int
    batch_id: int
    status: str
    error: str | None = None
    report_type: str
    export_format: str
    result_path: str | None = None
    created_at: datetime
    updated_at: datetime
