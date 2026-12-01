import json

from devtools.local_server import FakeLambdaContext, build_event
from fundrive.entrypoints.api import handler


def _invoke(method: str, path: str, headers: dict[str, str] | None = None) -> dict[str, object]:
    event = build_event(method, path, headers or {}, b"")
    return handler(event, FakeLambdaContext(aws_request_id="test"))  # type: ignore[arg-type]


def test_health_returns_ok_with_environment() -> None:
    result = _invoke("GET", "/v1/health")

    assert result["statusCode"] == 200
    body = json.loads(str(result["body"]))
    assert body == {"status": "ok", "version": "0.1.0", "environment": "local"}


def test_unknown_route_returns_problem_json_with_correlation_id() -> None:
    result = _invoke("GET", "/v1/does-not-exist", {"X-Correlation-Id": "corr-123"})

    assert result["statusCode"] == 404
    headers = result["headers"]
    assert isinstance(headers, dict)
    assert headers["Content-Type"] == "application/problem+json"
    body = json.loads(str(result["body"]))
    assert body["status"] == 404
    assert body["correlationId"] == "corr-123"
