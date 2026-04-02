from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import BaseModel, Field

if TYPE_CHECKING:
    from apps.reporting.models.report import Report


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

    @classmethod
    def from_model(cls, report: Report) -> ReportResponse:
        return cls(
            id=report.id,
            batch_id=report.batch_id,
            status=report.status,
            error=report.error,
            report_type=report.report_type,
            export_format=report.export_format,
            result_path=report.result_path,
            created_at=report.created_at,
            updated_at=report.updated_at,
        )
