import os

from api.definitions.exceptions import (
    BadRequestError,
    NotFoundError,
    NotImplementedApiError,
)
from api.v1.schemas import (
    BatchCreateRequest,
    BatchDetailResponse,
    BatchResponse,
    ReportResponse,
)
from apps.reporting.definitions.constants import (
    BatchStatus,
    ExportFormat,
    ReportType,
    SourceFormat,
    SourceProvider,
)
from apps.reporting.definitions.types import make_reader_key
from apps.reporting.models.batch import Batch
from apps.reporting.models.report import Report
from apps.reporting.registry import EXPORTERS, READERS, TRANSFORMERS
from fastapi import UploadFile
from services.worker.tasks import source_task
from sqlalchemy import delete, desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from utils.files import get_upload_path


class BatchHandler:
    @staticmethod
    def validate_reader(
        provider: SourceProvider,
        format_: SourceFormat,
    ) -> None:
        reader_key = make_reader_key(provider, format_)
        if reader_key not in READERS:
            raise NotImplementedApiError(
                detail=f"Reader for {provider}:{format_} is not implemented"
            )

    @staticmethod
    def validate_transformer(
        type_: ReportType,
    ) -> None:
        if type_ not in TRANSFORMERS:
            raise NotImplementedApiError(
                detail=f"Transformer for {type_} is not implemented"
            )

    @staticmethod
    def validate_exporter(
        format_: ExportFormat,
    ) -> None:
        if format_ not in EXPORTERS:
            raise NotImplementedApiError(
                detail=f"Exporter for {format_} is not implemented"
            )

    @classmethod
    async def create(  # noqa
        cls,
        payloads: list[BatchCreateRequest],
        file: UploadFile | None,
        session: AsyncSession,
    ) -> list[BatchResponse]:
        file_path: str | None = None

        for payload in payloads:
            if payload.source_provider == SourceProvider.FILE and not file:
                raise BadRequestError(
                    detail="File is required for file source provider"
                )

            cls.validate_reader(
                provider=payload.source_provider, format_=payload.source_format
            )

            for report_req in payload.reports:
                cls.validate_transformer(
                    type_=report_req.report_type,
                )
                cls.validate_exporter(
                    format_=report_req.export_format,
                )

        if file:
            extension = (
                file.filename.rsplit(".", 1)[-1].lower() if file.filename else None
            )

            if not extension or extension not in SourceFormat.allowed_extensions():
                raise BadRequestError(
                    detail=f"Unsupported file type: .{extension}. Allowed: {', '.join(SourceFormat.allowed_extensions())}"
                )

            upload_path = get_upload_path(extension)

            content = await file.read()
            with open(upload_path, "wb") as f:
                f.write(content)

            file_path = str(upload_path)

        results = []
        for payload in payloads:
            source = (
                file_path
                if payload.source_provider == SourceProvider.FILE
                else payload.source
            )

            batch = Batch(
                status=BatchStatus.PENDING,
                source_provider=payload.source_provider,
                source_format=payload.source_format,
                source=source,
            )
            session.add(batch)
            await session.flush()

            for report_req in payload.reports:
                report = Report(
                    batch_id=batch.id,
                    report_type=report_req.report_type,
                    export_format=report_req.export_format,
                )
                session.add(report)

            results.append(batch)

        await session.commit()

        for batch in results:
            await session.refresh(batch)

        for batch in results:
            await source_task.kiq(batch.id)

        return [
            BatchResponse(
                id=b.id,
                status=b.status,
                source_provider=b.source_provider,
                source_format=b.source_format,
                created_at=b.created_at,
                updated_at=b.updated_at,
            )
            for b in results
        ]

    @staticmethod
    async def detail(batch_id: int, session: AsyncSession) -> BatchDetailResponse:
        batch = await session.get(Batch, batch_id)
        if not batch:
            raise NotFoundError(detail=f"Batch {batch_id} not found")

        reports = (
            await session.scalars(select(Report).where(Report.batch_id == batch_id))
        ).all()

        return BatchDetailResponse(
            id=batch.id,
            status=batch.status,
            error=batch.error,
            source_provider=batch.source_provider,
            source_format=batch.source_format,
            created_at=batch.created_at,
            updated_at=batch.updated_at,
            reports=[
                ReportResponse(
                    id=r.id,
                    batch_id=r.batch_id,
                    status=r.status,
                    error=r.error,
                    report_type=r.report_type,
                    export_format=r.export_format,
                    result_path=r.result_path,
                    created_at=r.created_at,
                    updated_at=r.updated_at,
                )
                for r in reports
            ],
        )

    @staticmethod
    async def bulk_delete(ids: list[int], session: AsyncSession) -> None:
        batches = (await session.scalars(select(Batch).where(Batch.id.in_(ids)))).all()

        if not batches:
            raise NotFoundError(detail="No batches found")

        for batch in batches:
            reports = (
                await session.scalars(select(Report).where(Report.batch_id == batch.id))
            ).all()

            for report in reports:
                if report.result_path and os.path.exists(report.result_path):
                    os.remove(report.result_path)

            await session.execute(delete(Report).where(Report.batch_id == batch.id))

            if batch.source_cache_path and os.path.exists(batch.source_cache_path):
                os.remove(batch.source_cache_path)

            if (
                batch.source_provider == SourceProvider.FILE
                and batch.source
                and os.path.exists(batch.source)
            ):
                os.remove(batch.source)

        await session.execute(delete(Batch).where(Batch.id.in_(ids)))
        await session.commit()

    @staticmethod
    async def list(session: AsyncSession) -> list[BatchResponse]:
        batches = (
            await session.scalars(select(Batch).order_by(desc(Batch.created_at)))
        ).all()
        return [
            BatchResponse(
                id=b.id,
                status=b.status,
                error=b.error,
                source_provider=b.source_provider,
                source_format=b.source_format,
                created_at=b.created_at,
                updated_at=b.updated_at,
            )
            for b in batches
        ]
