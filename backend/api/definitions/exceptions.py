from typing import Any

from api.definitions.schemas import ErrorModel


class ApiException(Exception):
    status_code: int = 500
    app_code: str = "server_error"
    title: str = "Server Error"
    detail: str = "An unexpected error occurred."

    def __init__(
        self,
        detail: str | None = None,
        status_code: int | None = None,
        app_code: str | None = None,
        title: str | None = None,
        payload: dict[str, Any] | None = None,
    ):
        self.status_code = status_code or self.status_code
        self.app_code = app_code or self.app_code
        self.title = title or self.title
        self.detail_message = detail or self.detail
        self.payload = payload
        super().__init__(self.detail_message)

    def to_pydantic(self) -> ErrorModel:
        return ErrorModel(
            status_code=self.status_code,
            app_code=self.app_code,
            title=self.title,
            detail=self.detail_message,
        )


class BadRequestError(ApiException):
    status_code = 400
    app_code = "bad_request"
    title = "Bad Request"
    detail = "The request was invalid."


class NotFoundError(ApiException):
    status_code = 404
    app_code = "not_found"
    title = "Not Found"
    detail = "The requested resource was not found."


class NotImplementedApiError(ApiException):
    status_code = 501
    app_code = "not_implemented"
    title = "Not Implemented"
    detail = "This feature is not yet implemented."


class SchemaParsingError(ApiException):
    status_code = 422
    app_code = "schemas_parsing"
    title = "Validation Error"
    detail = "Request payload validation failed."


class InternalServerError(ApiException):
    status_code = 500
    app_code = "internal_server_error"
    title = "Internal Server Error"
    detail = "An unexpected error occurred."
