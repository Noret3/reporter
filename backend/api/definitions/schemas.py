from enum import StrEnum

from pydantic import BaseModel, Field


class ResponseStatus(StrEnum):
    SUCCESS = "success"
    ERROR = "error"


class ErrorModel(BaseModel):
    status_code: int = Field(default=400)
    app_code: str = Field(default="validation_error")
    title: str = Field(default="Corrupted payload")
    detail: str = Field(default="")


class ApiResponse[T: BaseModel | list[BaseModel]](BaseModel):
    status: ResponseStatus
    data: T | None = None


class BadResponse(BaseModel):
    status: ResponseStatus = ResponseStatus.ERROR
    data: ErrorModel
