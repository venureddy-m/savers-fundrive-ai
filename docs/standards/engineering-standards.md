# Engineering standards

These are the single source of truth for engineering practice. [CLAUDE.md](../../CLAUDE.md) and `.claude/rules/` link here; they do not restate these rules. Practices are *aligned with* AWS Well-Architected (including the Generative AI Lens), OWASP ASVS and the OWASP Top 10 for LLM Applications, NIST SSDF (SP 800-218) and OpenAPI 3.1. They are not a claim of formal compliance.

## 1. Design principles

- **Layering** (backend): `domain` (pure rules, no I/O) ← `application` (use cases; depends on `ports.py` Protocols) ← `adapters` / `generation` ← `entrypoints` (Lambda handlers). Dependencies point inward only.
- **SOLID, pragmatically:** single-purpose modules, dependency inversion at I/O boundaries, and no speculative abstractions or empty layers.
- **Deterministic first:** eligibility, scoring, matching, prioritization and authorization are code. LLMs are used only for prose (ADR-0006).
- **Contract first:** `contracts/openapi/fundrive-api.v1.yaml` changes before handlers do.

## 2. Code quality and tooling

| Area | Python (backend) | TypeScript (web) |
|---|---|---|
| Format | `ruff format` (line length 100) | Prettier |
| Lint | Ruff: E, W, F, I, B, UP, S (bandit), SIM, ASYNC, N, RUF, PL, PT | ESLint: typescript-eslint strict-type-checked, react-hooks, jsx-a11y |
| Types | mypy `--strict` | `tsc` with `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes` |
| Tests | pytest, pytest-cov, (hypothesis for rules) | Vitest, Testing Library (Playwright + axe for E2E) |
| Contract | jsonschema-based contract tests | `openapi-typescript` generated types |
| API lint | Spectral (`contracts/.spectral.yaml`) | — |

Suppressions (`# noqa`, `type: ignore`, `eslint-disable`) must name the specific rule and give a reason.

## 3. Naming

- Python: `snake_case` modules and functions, `PascalCase` classes, `UPPER_SNAKE` constants.
- TypeScript: `PascalCase` components and types, `camelCase` functions and variables; one component per file.
- API: `/v1/<plural-noun>` paths, `camelCase` JSON fields, `operationId` in `camelCase` verbNoun form.
- AWS resources: `fundrive-<env>-<component>`, all tagged `Project`, `Env`, `Owner`, `CostCenter`, `DataClass`.

## 4. API design

- OpenAPI 3.1 is the source of truth. Versioning is in the path (`/v1`), and changes within v1 are additive only.
- Errors use RFC 9457 `application/problem+json` (`type`, `title`, `status`, `detail`, `correlationId`) and never contain internal exception text.
- Pagination is cursor-based (`cursor`, `limit` ≤ 100; response includes `nextCursor`).
- Input is validated at the edge with Pydantic v2 models; unknown fields are rejected where the contract says `additionalProperties: false`.

## 5. Observability

- Structured JSON logs via the Powertools Logger, with the correlation ID taken from `x-correlation-id` or the API Gateway request ID.
- **No PII in logs.** Log entity IDs, not names, emails or phone numbers.
- Metrics use Powertools Metrics (EMF); traces use X-Ray via Powertools Tracer.

## 6. Resilience

| Dependency | Timeout | Retries |
|---|---|---|
| Bedrock | 20 s | 3, exponential backoff + jitter on throttling/5xx |
| Location | 5 s | 2 |
| CRM | 10 s per page | 3, honour `Retry-After` |

- If Bedrock fails, fall back to the deterministic template. If the CRM fails, report `CRM_UNAVAILABLE`, never "no history".
- Limit load with API Gateway throttling, WAF rate rules and Lambda reserved concurrency.
- Idempotency: Powertools Idempotency (DynamoDB) for the scheduled scan (key: scan date) and draft generation (key: recommendation + prompt version).

## 7. Configuration and secrets

- Typed settings (`fundrive.config.Settings`, `FUNDRIVE_*` variables). Nothing environment-specific in code.
- Secrets live in AWS Secrets Manager; non-secret runtime config in SSM Parameter Store; feature flags in AWS AppConfig. Side-effect flags default to off.
- `.env` files are local-only and git-ignored. Commit only `.env.example` files.

## 8. Dependencies and builds

- Python: `uv.lock` committed; CI uses `uv sync --locked`.
- Web: `pnpm-lock.yaml` committed; `save-exact`; CI uses `--frozen-lockfile`.
- GitHub Actions are pinned to commit SHAs. Dependabot runs weekly with grouped updates.
- A new dependency needs a PR justification covering purpose, maintenance status, licence and size.

## 9. Frontend: accessibility and UX

- Target WCAG 2.2 AA: semantic HTML, labelled form controls, keyboard operation, visible focus, a contrast ratio of at least 4.5:1, and responsive layout down to 360 px.
- Untrusted content is rendered as text only; HTML injection is banned by lint.
- AI-generated drafts are clearly labelled and editable, and never auto-sent.

## 10. Documentation

- README per top-level area where needed. Guides live in `docs/guides`; runbooks in `docs/runbooks`.
- Architecture decisions are ADRs ([template](../adr/0000-template.md)), one decision per file, never edited after acceptance (supersede instead).
- Requirements are tagged Confirmed, Prototype, Recommendation or Assumption, and traced in `docs/requirements/traceability.md`.
- Diagrams are Mermaid in Markdown, so they are versioned and diffable.

## 11. Testing (summary)

- Default CI runs unit, contract and component tests on synthetic, deterministic fixtures, with no network.
- `@pytest.mark.live` tests (real AWS, CRM or models) run only in dedicated workflows.
- Coverage is a signal, not a gate on its own. Target 85% or more for `domain/` and `generation/validators`.
