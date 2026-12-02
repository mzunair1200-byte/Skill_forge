"""Plain-language errors. Every error response is {"detail": "<message>"} with no stack trace (NFR-S07)."""

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger("skillforge")

PROFILE_NOT_FOUND = "Profile not found."


def not_found(message: str = PROFILE_NOT_FOUND) -> HTTPException:
    return HTTPException(status_code=404, detail=message)


def bad_request(message: str) -> HTTPException:
    return HTTPException(status_code=400, detail=message)


def _describe_validation_error(exc: RequestValidationError) -> str:
    errors = exc.errors()
    if not errors:
        return "Some of the information sent was not valid."
    first = errors[0]
    message = str(first.get("msg", "is not valid"))
    if first.get("type") == "value_error":
        # Our own plain sentences from validators (raise ValueError("...")): show them as they are.
        return message.removeprefix("Value error, ")
    field = ".".join(str(p) for p in first.get("loc", ()) if p not in ("body", "query", "path"))
    return f"Some of the information sent was not valid ({field}: {message})." if field else (
        f"Some of the information sent was not valid ({message})."
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def _validation(_request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": _describe_validation_error(exc)})

    @app.exception_handler(Exception)
    async def _unexpected(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Something went wrong on our side. Please try again in a moment."},
        )
