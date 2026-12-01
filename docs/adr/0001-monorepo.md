# ADR-0001: Single private monorepo

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

A small team delivers the frontend, backend, agents, integrations, infrastructure and contracts. These change together: an API change touches the contract, the backend and the web app in one PR.

## Decision

Use one private repository (`savers-fundrive-ai`) holding `apps/web`, `backend`, `contracts`, `infra`, `data`, `evals`, `docs` and `scripts`. Python uses uv; TypeScript uses pnpm workspaces.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| Polyrepo (web / api / infra) | Independent release cadence | Cross-repo contract drift, more CI plumbing, overkill for the team size |

## Consequences

One PR can change contract, backend and web atomically, and CI runs every gate. CI path filters can be added if build times grow.
