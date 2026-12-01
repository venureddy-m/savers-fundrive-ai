# ADR-0008: AWS-first services, with recorded exceptions

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

Engagement direction: use AWS-native services wherever possible, to limit cost and integration complexity.

## Decision

Use AWS managed services by default.

| Capability | Choice |
|---|---|
| Hosting / edge | CloudFront, S3 (OAC), ACM, AWS WAF |
| Identity | Cognito, federated to the customer IdP; Amplify JS Auth in the SPA |
| Compute / API / schedule | Lambda + Powertools, API Gateway HTTP API, EventBridge Scheduler, SQS DLQ |
| AI | Bedrock Converse, Guardrails, Knowledge Bases (S3 Vectors) |
| Geo | Amazon Location Places v2 |
| Data / config | DynamoDB, Secrets Manager, SSM Parameter Store, AppConfig feature flags |
| Observability | CloudWatch, X-Ray, Bedrock invocation logging |
| IaC | AWS CDK + cdk-nag |
| AI evaluation | Bedrock Evaluations (live); deterministic validators in pytest (offline) |
| Code security | Amazon Inspector Code Security (SAST, SCA, IaC) + Inspector Lambda scanning |
| CI compute | CodeBuild-hosted GitHub Actions runners, once the sandbox account exists |
| Load testing | Distributed Load Testing on AWS |
| Cost | AWS Budgets, Cost Anomaly Detection |

## Recorded exceptions

| Tool | Reason no AWS service is used |
|---|---|
| GitHub + GitHub Actions | Enterprise source control is GitHub; Actions orchestrates the pipeline (compute on CodeBuild) |
| gitleaks | Pre-commit and CI secret scanning; there is no AWS pre-commit equivalent |
| pip-audit, pnpm audit | Fast PR-time dependency audit until Inspector Code Security is connected |
| OWASP ZAP (Phase 7) | AWS has no managed DAST service |
| Language libraries and dev tools (pytest, Ruff, mypy, React, Vite, Vitest, ESLint, Spectral) | Libraries, not platforms; out of scope of this directive |
| Claude Code | AI-assisted development tool chosen for the team |

## Consequences

Every new tool proposal must check for an AWS option first. Any new exception requires an update to this ADR in the same PR.
