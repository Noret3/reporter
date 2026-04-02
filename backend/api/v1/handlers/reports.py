import os
from pathlib import Path

from api.definitions.exceptions import NotFoundError
from apps.reporting.models.report import Report
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession


class ReportHandler:
    @staticmethod
    async def get_result(report_id: int, session: AsyncSession) -> Path:
        report = await session.get(Report, report_id)
        if not report:
            raise NotFoundError(detail=f"Report {report_id} not found")

        if not report.result_path:
            raise NotFoundError(detail=f"Report {report_id} result is not ready")

        return Path(report.result_path)

    @staticmethod
    async def bulk_delete(ids: list[int], session: AsyncSession) -> None:
        reports = (
            await session.scalars(select(Report).where(Report.id.in_(ids)))
        ).all()

        if not reports:
            raise NotFoundError(detail="No reports found")

        for report in reports:
            if report.result_path and os.path.exists(report.result_path):
                os.remove(report.result_path)

        await session.execute(delete(Report).where(Report.id.in_(ids)))
        await session.commit()
