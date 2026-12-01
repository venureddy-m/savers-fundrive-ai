# ADR-0005: AWS CDK v2 (TypeScript) for infrastructure

- **Status:** Accepted (implementation in Phase 5)
- **Date:** 2026-12-01

## Context

The prototype uses CloudFormation plus an imperative `deploy.sh` that pushes Lambda code outside the stack (drift). We need multi-environment, multi-account deployment (Caelion sandbox, then customer accounts), with no hardcoded account IDs, regions or names.

## Decision

- AWS CDK v2 in TypeScript under `infra/`.
- One app, with per-environment config in `infra/config/<env>.ts`.
- cdk-nag (AwsSolutions) and CDK assertion tests run in CI.
- Deploy from GitHub Actions through OIDC-assumed roles per account.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| CDK in Python | Same language as the backend | Smaller CDK example and construct ecosystem; Node is required for CDK anyway |
| SAM / raw CloudFormation | Simple for Lambda | Weak abstraction for CloudFront, Cognito, WAF and multi-env setups |
| Terraform | Popular | Third-party; conflicts with the AWS-first direction (ADR-0008) |

## Consequences

Type-checked infrastructure with automated security linting. An assertion test guarantees that no deployed stack sets `FUNDRIVE_ENV=local`.
