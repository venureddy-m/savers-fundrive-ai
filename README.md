# Savers FUNDrive AI Platform

AI-assisted prospecting for the Savers **FUNDrive** program. Nonprofits such as schools, churches, sports leagues and scouts run clothing and housewares collection drives, and Savers buys the goods. The platform gives sales reps:

- **Strategic Outreach:** a daily, explainable, prioritized list of Re-up, Cold and Cancelled win-back opportunities from CRM history, with grounded email *drafts*.
- **Vertical Marketing:** ZIP code + radius + category leads to nearby organizations (Amazon Location), matched against the CRM, scored, with call-script *drafts*.

Drafts are for human review. The platform sends no emails and makes no CRM writes unless that is explicitly approved.

> **Status:** Phase 1 foundation. The API health endpoint and web shell run locally. Agents arrive in the next milestones; see [docs/requirements/functional.md](docs/requirements/functional.md).

## Quick start (Windows, PowerShell 7)

Prerequisites: Git, [uv](https://docs.astral.sh/uv/), Node.js 22 LTS. No AWS account or customer credentials are needed. See the [local development guide](docs/guides/local-development.md).

```powershell
./scripts/bootstrap.ps1   # Python 3.13 + deps (uv), pnpm + deps
./scripts/dev.ps1         # API http://127.0.0.1:8000  +  web http://localhost:5173
./scripts/check.ps1       # all quality gates (same as CI)
```

## Repository map

| Path | Purpose |
|---|---|
| [backend/](backend/) | Python 3.13 Lambda code (Powertools), layered: domain → application → adapters → entrypoints |
| [apps/web/](apps/web/) | React 19 + TypeScript + Vite SPA |
| [contracts/openapi/](contracts/openapi/) | API contract: the source of truth for backend and frontend |
| [docs/](docs/) | Requirements, architecture, ADRs, standards, guides |
| [docs/plan/](docs/plan/implementation-plan.md) | Approved implementation plan and roadmap (living document) |
| [scripts/](scripts/) | PowerShell developer entry points |
| [.claude/](.claude/) | Claude Code rules, skills and reviewer agent (see [CLAUDE.md](CLAUDE.md)) |

## Architecture

The architecture is AWS-native: CloudFront + S3 + WAF, Cognito (federated to the customer IdP), API Gateway HTTP API, Lambda (Python), Bedrock (Converse, Guardrails, Knowledge Bases), Amazon Location Places v2, DynamoDB, EventBridge Scheduler, Secrets Manager, AppConfig and CloudWatch, deployed with AWS CDK. See [docs/architecture/overview.md](docs/architecture/overview.md) and the [ADRs](docs/adr/).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Report security issues as described in [SECURITY.md](SECURITY.md).
