# ADR-0002: Rebuild, porting domain rules and data from the prototype

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

The demo prototype (`Caelion-Savers`) assessment is in [docs/prototype/assessment.md](../prototype/assessment.md). Key findings:

- The UI is a single HTML file that generates its data in the browser and never calls the API.
- The Lambdas are rule- and template-based. They make no Bedrock, Location, Knowledge Base, DynamoDB-read or CRM calls.
- There are no tests, dependency manifests or CI.
- The prototype contains valuable *domain knowledge*: the three opportunity types, the vertical scoring formula, priority bands, synthetic datasets and the DynamoDB access patterns.

## Decision

Build a new codebase. Port the business rules as tested pure functions, using an injected clock and configurable thresholds. Normalize the synthetic data, with a pinned reference date and no invented contact details. Keep the prototype as a read-only reference and demo.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| Adopt and enhance in place | Continuity | Almost every line would change; no structure to build on |
| Refactor in place | — | The AI and integration layers do not exist, so there is nothing to refactor towards |

## Consequences

Clean layering and tests from day one, and the demo stays usable. The ported rules still need customer validation (they are prototype assumptions).
