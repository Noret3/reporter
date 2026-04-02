from typing import Annotated

from api.definitions.responses import get_response
from api.v1.constants import ReportEndpoint, RouterPath, RouterTag
from api.v1.handlers.reports import ReportHandler
from api.v1.schemas import ReportDeleteRequest
from db.session import get_session
from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix=f"/{RouterPath.REPORTS}", tags=[RouterTag.REPORTS])


@router.get(
    ReportEndpoint.RESULT,
    summary="Download report result",
    description="""
    Downloads the generated report file. 
    Returns 404 if the report is not found or result is not ready yet.
    """,
)
async def get_report_result(
    report_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> FileResponse:
    result_path = await ReportHandler.get_result(report_id, session)
    return FileResponse(path=result_path, filename=result_path.name)


@router.delete(
    ReportEndpoint.ROOT,
    summary="Delete reports",
    description="Deletes specified reports and their result files from disk.",
)
async def delete_reports(
    payload: ReportDeleteRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> JSONResponse:
    await ReportHandler.bulk_delete(payload.ids, session)
    return get_response(None)
