"""RFC 9457 problem+json error responses.

Every error returned by the API uses this shape and carries the correlation id.
Internal exception details are never returned to callers.
"""

from http import HTTPStatus

from aws_lambda_powertools.event_handler import Response
from pydantic import BaseModel, Field

PROBLEM_CONTENT_TYPE = "application/problem+json"


class Problem(BaseModel):
    type: str = "about:blank"
    title: str
    status: int
    detail: str | None = None
    correlation_id: str | None = Field(default=None, serialization_alias="correlationId")


def problem_response(
    status: HTTPStatus,
    correlation_id: str | None,
    detail: str | None = None,
) -> Response[str]:
    problem = Problem(
        title=status.phrase,
        status=status.value,
        detail=detail,
        correlation_id=correlation_id,
    )
    return Response(
        status_code=status.value,
        content_type=PROBLEM_CONTENT_TYPE,
        body=problem.model_dump_json(by_alias=True, exclude_none=True),
    )
