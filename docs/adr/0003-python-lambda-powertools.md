# ADR-0003: Python 3.13 on AWS Lambda with Powertools

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

The prototype backend is Python, and the team is fluent in it. AWS Lambda supports `python3.13`, with deprecation scheduled for 2029-06 per the AWS Lambda runtimes documentation. We need validation, OpenAPI support, structured logging, tracing, metrics and idempotency.

## Decision

- Run Python 3.13 on Lambda (arm64).
- Use Powertools for AWS Lambda (Python): `APIGatewayHttpResolver` with Pydantic validation, Logger with correlation IDs, Tracer, Metrics and Idempotency.
- Configuration comes from `pydantic-settings` and dependency management from uv.
- Run locally through a dev-only HTTP shim (`backend/devtools/local_server.py`). It builds real HTTP API v2 events, so local and deployed code paths are identical.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| FastAPI + Lambda Web Adapter | Familiar, built-in local server | Extra layer and dependency; less AWS-native (ADR-0008) |
| Python 3.14 | Newer | Less library maturity today |
| SAM local for development | Official | Requires Docker; slower loop |

## Consequences

AWS-native operational features with no Docker needed locally. The local shim is a small piece of dev-only code, guarded by tests and an environment check.
