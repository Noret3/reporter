from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from api.v1.schemas.reports import ReportResponse
from apps.reporting.definitions.constants import (
    ExportFormat,
    ReportType,
    SourceFormat,
    SourceProvider,
)
from pydantic import BaseModel, Field, model_validator

if TYPE_CHECKING:
    from apps.reporting.models.batch import Batch


class ReportRequest(BaseModel):
    report_type: ReportType
    export_format: ExportFormat


class BatchCreateRequest(BaseModel):
    source_provider: SourceProvider
    source_format: SourceFormat | None = None
    source: str | None = None
    reports: list[ReportRequest] = Field(min_length=1)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, BatchCreateRequest):
            return NotImplemented
        return (
            self.source_provider == other.source_provider
            and self.source_format == other.source_format
            and self.source == other.source
        )

    def __hash__(self) -> int:
        return hash((self.source_provider, self.source_format, self.source))


class BatchListRequest(BaseModel):
    batches: list[BatchCreateRequest] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_batches(self) -> BatchListRequest:
        seen = set()
        for batch in self.batches:
            if batch in seen:
                raise ValueError("Duplicate source in batch list")
            seen.add(batch)

            if batch.source_provider == SourceProvider.API and not batch.source:
                raise ValueError("source (URL) is required for API provider")

        return self


class BatchDeleteRequest(BaseModel):
    ids: list[int] = Field(min_length=1)


class BatchResponse(BaseModel):
    id: int
    status: str
    error: str | None = None
    source_provider: str
    source_format: str | None = None
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_model(cls, batch: Batch) -> BatchResponse:
        return cls(
            id=batch.id,
            status=batch.status,
            error=batch.error,
            source_provider=batch.source_provider,
            source_format=batch.source_format,
            created_at=batch.created_at,
            updated_at=batch.updated_at,
        )


class BatchDetailResponse(BatchResponse):
    reports: list[ReportResponse] = []
