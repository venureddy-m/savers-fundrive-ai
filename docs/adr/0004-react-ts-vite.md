# ADR-0004: React + TypeScript + Vite for the web app

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

The prototype UI is vanilla JS that renders with unescaped `innerHTML` (an XSS risk). The production UI needs typed API integration, accessibility, testing and maintainability.

## Decision

- React 19 with TypeScript (strict) and Vite.
- TanStack Query for server state.
- API types generated from the OpenAPI contract (`openapi-typescript`).
- Amplify JS (Auth category only) for Cognito sign-in, added in Phase 5.
- ESLint (typescript-eslint strict, react-hooks, jsx-a11y) bans `dangerouslySetInnerHTML` and `innerHTML` assignment.
- Vitest + Testing Library for tests.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| Keep vanilla JS | No build | No types, no component tests, XSS-prone |
| Next.js | Full-stack features | SSR is not needed; static hosting on S3/CloudFront is simpler |

## Consequences

A static SPA build hosted on S3 + CloudFront, with a type-safe contract between the UI and the API.
