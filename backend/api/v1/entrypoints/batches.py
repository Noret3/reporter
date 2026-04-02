import json
from typing import Annotated

from api.definitions.exceptions import BadRequestError
from api.definitions.responses import get_response
from api.v1.constants import BatchEndpoint, RouterPath, RouterTag
from api.v1.handlers.batches import BatchHandler
from api.v1.schemas import BatchDeleteRequest, BatchListRequest
from db.session import get_session
from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix=f"/{RouterPath.BATCHES}", tags=[RouterTag.BATCHES])

PAYLOAD_EXAMPLE = json.dumps(
    {
        "batches": [
            {
                "source_provider": "file",
                "source_format": "csv",
                "reports": [{"report_type": "EXPENSIVE", "export_format": "json"}],
            }
        ]
    }
)


@router.post(
    BatchEndpoint.ROOT,
    summary="Create report batches",
    description="""
    Submit one or more batches for report generation. 
    Each batch defines a data source and a list of reports to generate. 
    Attach a file via multipart for `file` provider.
    """,
)
async def create_batches(
    session: Annotated[AsyncSession, Depends(get_session)],
    payload: Annotated[
        str,
        Form(description="JSON string of BatchListRequest", examples=[PAYLOAD_EXAMPLE]),
    ],
    file: Annotated[
        UploadFile | None, File(description="Source file for file provider")
    ] = None,
) -> JSONResponse:
    try:
        batch_list = BatchListRequest(**json.loads(payload))
    except (json.JSONDecodeError, ValueError, ValidationError) as e:
        raise BadRequestError(detail=str(e)) from e

    batches = await BatchHandler.create(batch_list.batches, file, session)
    return get_response(batches, status_code=202)


@router.get(
    BatchEndpoint.ROOT,
    summary="List all batches",
    description="Returns a list of all batches ordered by creation date (newest first).",
)
async def list_batches(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> JSONResponse:
    batches = await BatchHandler.list(session)
    return get_response(batches)


@router.get(
    BatchEndpoint.DETAIL,
    summary="Get batch details",
    description="Returns batch info with all associated reports and their statuses.",
)
async def get_batch(
    batch_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> JSONResponse:
    batch = await BatchHandler.detail(batch_id, session)
    return get_response(batch)


@router.delete(
    BatchEndpoint.ROOT,
    summary="Delete batches",
    description="""
    Deletes specified batches along with all associated 
    reports and files (uploads, cache, results).""",
)
async def delete_batches(
    payload: BatchDeleteRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> JSONResponse:
    await BatchHandler.bulk_delete(payload.ids, session)
    return get_response(None)
