---
paths:
  - "backend/**"
---

# Backend rules (Python)

- Layering: `domain` has no I/O. `application` depends on `ports.py` Protocols only. AWS and HTTP code lives only in `adapters/`. Lambda handlers in `entrypoints/` stay thin.
- Validate every boundary with Pydantic v2 (API input, CRM records, Location responses, LLM output).
- Errors go out as RFC 9457 problem+json via `fundrive.entrypoints.problems`. Never return exception text.
- Log with the Powertools `Logger`: structured, correlation ID attached, **IDs only, no PII**.
- Inject time through a `Clock` port. Never call `datetime.now()` in domain or application code.
- Every external call needs an explicit timeout and bounded retries with jitter.
- Typing: `mypy --strict` must pass. Do not add `type: ignore` without an error code and a reason.
- Tests: a pytest unit test for each rule or branch. Mark tests that touch real AWS or customer systems `@pytest.mark.live`.
- Full standards: `docs/standards/engineering-standards.md`.
