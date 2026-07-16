import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from core.exceptions import (
  TodoNotFoundError,
  UserAlreadyExistsError,
)

logger = logging.getLogger(__name__)

def create_error_response(
    *,
    status_code: int,
    code: str,
    message: str,
    errors: list[dict[str, Any]] | None = None,
) -> JSONResponse:
  content: dict[str, Any] = {
    "code": code,
    "message": message,
  }

  if errors is not None:
    content["errors"] = errors

  return JSONResponse(
    status_code=status_code,
    content=content,
  )

async def todo_not_found_handler(
    request: Request,
    exc: TodoNotFoundError,
) -> JSONResponse:
  return create_error_response(
    status_code=status.HTTP_404_NOT_FOUND,
    code="TODO_NOT_FOUND",
    message=f"Todo {exc.todo_id} does not exist.",
  )

async def user_already_exists_handler(
    request: Request,
    exc: UserAlreadyExistsError,
) -> JSONResponse:
  return create_error_response(
    status_code=status.HTTP_409_CONFLICT,
    code="USER_ALREADY_EXISTS",
    message=(
      f"User with email {exc.email} "
      "already exists"
    ),
  )

async def validadtion_error_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
  errors = []

  for error in exc.errors():
    field = ".".join(
      str(location)
      for location in error["loc"]
      if location != "body"
    )

    errors.append(
      {
        "field": field,
        "message": error["msg"],
        "type": error["type"]
      }
    )

  return create_error_response(
    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
    code="VALIDATION_ERROR",
    message="Request validation failed.",
    errors=errors,
  )

async def database_error_handler(
    request: Request,
    exc: SQLAlchemyError,
) -> JSONResponse:
  logger.error(
    "Database error: %s %s",
    request.method,
    request.url.path,
    exc_info=(type(exc), exc, exc.__traceback__),
  )

  return create_error_response(
    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    code="DATABASE_ERROR",
    message="A database error occured"
  )

async def unexpected_error_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
  logger.error(
    "Unhandled error: %s %s",
    request.method,
    request.url.path,
    exc_info=(type(exc), exc, exc.__traceback__),
  )

  return create_error_response(
    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    code="INTERNAL_SERVER_ERROR",
    message="An unexpected error occured."
  )

def register_exception_handlers(app: FastAPI) -> None:
  app.add_exception_handler(
    TodoNotFoundError,
    todo_not_found_handler
  )
  app.add_exception_handler(
    UserAlreadyExistsError,
    user_already_exists_handler,
  )
  app.add_exception_handler(
    RequestValidationError,
    validadtion_error_handler
  )
  app.add_exception_handler(
    SQLAlchemyError,
    database_error_handler
  )
  app.add_exception_handler(
    Exception,
    unexpected_error_handler
  )