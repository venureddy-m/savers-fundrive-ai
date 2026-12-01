"""Checks the running API against contracts/openapi/fundrive-api.v1.yaml.

The OpenAPI file is the source of truth: every documented operation must be implemented,
and implemented responses must validate against the documented schemas.
"""

import json
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

from devtools.local_server import FakeLambdaContext, build_event
from fundrive.entrypoints.api import handler

REPO_ROOT = Path(__file__).resolve().parents[3]
CONTRACT_PATH = REPO_ROOT / "contracts" / "openapi" / "fundrive-api.v1.yaml"
CONTRACT: dict[str, Any] = yaml.safe_load(CONTRACT_PATH.read_text(encoding="utf-8"))
CONTRACT_URI = "urn:fundrive:contract"
REGISTRY: Registry[Any] = Registry().with_resource(
    CONTRACT_URI, Resource.from_contents(CONTRACT, default_specification=DRAFT202012)
)


def _validator_for(ref: str) -> Draft202012Validator:
    return Draft202012Validator({"$ref": f"{CONTRACT_URI}{ref}"}, registry=REGISTRY)


def _invoke(method: str, path: str) -> dict[str, Any]:
    event = build_event(method, path, {}, b"")
    result: dict[str, Any] = handler(event, FakeLambdaContext(aws_request_id="contract"))  # type: ignore[arg-type]
    return result


def _documented_get_operations() -> list[str]:
    return [path for path, item in CONTRACT["paths"].items() if "get" in item and "{" not in path]


@pytest.mark.parametrize("path", _documented_get_operations())
def test_documented_get_operation_is_implemented(path: str) -> None:
    assert _invoke("GET", path)["statusCode"] != 404


def test_health_response_matches_schema() -> None:
    result = _invoke("GET", "/v1/health")
    _validator_for("#/components/schemas/HealthResponse").validate(json.loads(result["body"]))


def test_error_response_matches_problem_schema() -> None:
    result = _invoke("GET", "/v1/not-a-route")
    assert result["headers"]["Content-Type"] == "application/problem+json"
    _validator_for("#/components/schemas/Problem").validate(json.loads(result["body"]))
