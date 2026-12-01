# Requirements traceability

Update this table in the same PR that implements or tests a requirement.

| Requirement | Design / ADR | Implementation | Tests | Status |
|---|---|---|---|---|
| Platform health (`/v1/health`) | ADR-0003 | `backend/src/fundrive/entrypoints/api.py` | `tests/unit/test_api.py`, `tests/contract/test_openapi_contract.py`, `apps/web/src/App.test.tsx` | Done |
| Local bypass impossible when deployed | ADR-0003, ADR-0005 | `backend/devtools/local_server.py` (env guard), wheel config | `tests/unit/test_packaging.py`, CI wheel check | Done (CDK assertion in Phase 5) |
| SO-1 … SO-10 | ADR-0006, ADR-0007 | — | — | Not started (M1 next slice: SO-3 to SO-7) |
| VM-1 … VM-8 | ADR-0006, ADR-0007 | — | — | Not started |
