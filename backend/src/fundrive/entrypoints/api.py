"""HTTP API Lambda handler (API Gateway HTTP API, payload format 2.0).

Authentication is enforced by the API Gateway JWT authorizer in deployed environments.
This module never contains an authentication bypass; the local dev server supplies
claims in the same request-context shape the authorizer would.
"""

from http import HTTPStatus
from typing import Any

from aws_lambda_powertools import Logger
from aws_lambda_powertools.event_handler import APIGatewayHttpResolver, Response
from aws_lambda_powertools.event_handler.exceptions import NotFoundError
from aws_lambda_powertools.event_handler.openapi.exceptions import RequestValidationError
from aws_lambda_powertools.logging import correlation_paths
from aws_lambda_powertools.utilities.typing import LambdaContext
from pydantic import BaseModel

from fundrive.config import get_settings
from fundrive.entrypoints.problems import problem_response

CORRELATION_HEADER = "x-correlation-id"

logger = Logger(service="fundrive-api")
app = APIGatewayHttpResolver(enable_validation=True)


class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str


def _correlation_id() -> str | None:
    event = app.current_event
    header_value = event.headers.get(CORRELATION_HEADER)
    return header_value or event.request_context.request_id


@app.get("/v1/health")
def get_health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(status="ok", version=settings.app_version, environment=settings.env)


@app.exception_handler(RequestValidationError)
def handle_validation_error(_: RequestValidationError) -> Response[str]:
    return problem_response(HTTPStatus.UNPROCESSABLE_ENTITY, _correlation_id(), "Invalid request.")


@app.not_found
def handle_not_found(_: NotFoundError) -> Response[str]:
    return problem_response(HTTPStatus.NOT_FOUND, _correlation_id())


@app.exception_handler(Exception)
def handle_unexpected_error(_: Exception) -> Response[str]:
    logger.exception("Unhandled error")
    return problem_response(HTTPStatus.INTERNAL_SERVER_ERROR, _correlation_id())


@logger.inject_lambda_context(correlation_id_path=correlation_paths.API_GATEWAY_HTTP)
def handler(event: dict[str, Any], context: LambdaContext) -> dict[str, Any]:
    logger.setLevel(get_settings().log_level)
    return app.resolve(event, context)
