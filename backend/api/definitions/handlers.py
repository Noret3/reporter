from api.definitions.exceptions import (
    ApiException,
    InternalServerError,
    SchemaParsingError,
)
from api.definitions.responses import get_response
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from settings.logger import LOGGER


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiException)
    async def api_exception_handler(
        request: Request, exc: ApiException
    ) -> JSONResponse:
        return get_response(exc.to_pydantic())

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        errors = exc.errors()
        detail = ", ".join(error.get("msg", "") for error in errors)
        return get_response(SchemaParsingError(detail=detail).to_pydantic())

    @app.exception_handler(Exception)
    async def general_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        LOGGER.exception(
            "Unhandled exception at %s %s: %s",
            request.method,
            request.url.path,
            exc,
        )
        return get_response(InternalServerError().to_pydantic())
