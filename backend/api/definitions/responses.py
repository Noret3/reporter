from typing import Any

from api.definitions.schemas import ErrorModel, ResponseStatus
from fastapi.responses import JSONResponse
from pydantic import BaseModel

type PydanticData = BaseModel | list[BaseModel]


def get_response(
    data: PydanticData | None = None,
    status_code: int = 200,
    headers: dict[str, Any] | None = None,
) -> JSONResponse:
    if isinstance(data, ErrorModel):
        body = {
            "status": ResponseStatus.ERROR,
            "data": data.model_dump(by_alias=True, mode="json"),
        }
        return JSONResponse(
            content=body,
            status_code=data.status_code,
            headers=headers,
        )

    serialized: list[dict[str, Any]] | dict[str, Any] | None
    if isinstance(data, list):
        serialized = [item.model_dump(by_alias=True, mode="json") for item in data]
    elif isinstance(data, BaseModel):
        serialized = data.model_dump(by_alias=True, mode="json")
    else:
        serialized = None

    body = {
        "status": ResponseStatus.SUCCESS,
        "data": serialized,
    }
    return JSONResponse(
        content=body,
        status_code=status_code,
        headers=headers,
    )
