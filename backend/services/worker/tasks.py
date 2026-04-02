import os

from api.v1.schemas.batches import ReportRequest
from apps.reporting.definitions.constants import (
    BatchStatus,
    ReportStatus,
    SourceProvider,
)
from apps.reporting.models.batch import Batch
from apps.reporting.models.report import Report
from apps.reporting.pipeline import process_report, process_source
from db.session import async_session
from services.worker.base import taskiq_broker
from settings.logger import LOGGER
from sqlalchemy import select


@taskiq_broker.task
async def source_task(batch_id: int, report_requests: list[ReportRequest]) -> None:
    async with async_session() as session:
        batch = await session.get(Batch, batch_id)
        if not batch:
            LOGGER.error("Batch %d not found", batch_id)
            return

        try:
            batch.status = BatchStatus.PROCESSING
            await session.commit()

            cache_path = await process_source(
                source_provider=batch.source_provider,
                source_format=batch.source_format,
                source=batch.source,
                report_types=[r.report_type for r in report_requests],
            )

            batch.source_cache_path = cache_path
            await session.commit()

            reports: list[Report] = list()
            for req in report_requests:
                report = Report(
                    batch_id=batch.id,
                    report_type=req.report_type,
                    export_format=req.export_format,
                )
                session.add(report)
                reports.append(report)

            await session.commit()

            for report in reports:
                await report_task.kiq(report.id, cache_path)

            LOGGER.info("Batch %d: launched %d report tasks", batch_id, len(reports))

        except Exception as e:
            LOGGER.exception("Batch %d: source processing failed", batch_id)
            batch.status = BatchStatus.FAILED
            batch.error = str(e)
            await session.commit()


@taskiq_broker.task
async def report_task(report_id: int, cache_path: str) -> None:
    async with async_session() as session:
        report = await session.get(Report, report_id)
        if not report:
            LOGGER.error("Report %d not found", report_id)
            return

        try:
            report.status = ReportStatus.TRANSFORMING
            await session.commit()

            result_path = await process_report(
                cache_path=cache_path,
                report_type=report.report_type,
                export_format=report.export_format,
            )

            report.result_path = result_path
            report.status = ReportStatus.COMPLETED
            await session.commit()

            await _check_batch_completion(report.batch_id, cache_path)

        except Exception as e:
            LOGGER.exception("Report %d: processing failed", report_id)
            report.status = ReportStatus.FAILED
            report.error = str(e)
            await session.commit()

            await _check_batch_completion(report.batch_id, cache_path)


async def _check_batch_completion(batch_id: int, cache_path: str) -> None:
    async with async_session() as session:
        reports = (
            await session.scalars(select(Report).where(Report.batch_id == batch_id))
        ).all()

        if all(
            r.status in (ReportStatus.COMPLETED, ReportStatus.FAILED) for r in reports
        ):
            batch = await session.get(Batch, batch_id)

            if any(r.status == ReportStatus.FAILED for r in reports):
                batch.status = BatchStatus.FAILED
            else:
                batch.status = BatchStatus.COMPLETED

            await session.commit()

            if cache_path and os.path.exists(cache_path):
                os.remove(cache_path)
                LOGGER.debug("Batch %d: cache cleaned at %s", batch_id, cache_path)

            if (
                batch.source_provider == SourceProvider.FILE
                and batch.source
                and os.path.exists(batch.source)
            ):
                os.remove(batch.source)
                LOGGER.debug("Batch %d: upload cleaned at %s", batch_id, batch.source)

            LOGGER.info("Batch %d: completed", batch_id)
