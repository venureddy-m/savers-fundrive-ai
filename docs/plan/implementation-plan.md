# Savers FUNDrive AI Platform — Implementation Plan (v0.1)

> **Status:** Approved 2026-12-01. Phase 1 foundation committed (`chore: initial repository foundation`). Living document: update it in the same PR as any change of plan.
> **Redacted repo copy.** Meeting-transcript quotes and timestamps are paraphrased; `[T]` marks content sourced from the kickoff discussion (2026-11-24, notes held outside the repo).
> Date: 2026-12-01. Author: Claude (with Venu Reddy). Audience: Venu (tech lead), Kapil (SA), Vasudev (engagement head).

## Context

Savers (a thrift retailer in the US and Canada, operating as Savers/Value Village) runs FUNDrive. Nonprofits such as schools, churches, sports leagues and scouts collect used clothing and housewares, and Savers buys the goods and pays the organization. Sales reps find and re-engage these organizations by hand today: CRM lookups, Excel tracking, and Google Maps searches by ZIP code. Caelion demoed two AI agents, the **Strategic Outreach Agent** and the **Vertical Marketing Agent**. The customer approved the proposal in principle, and the SOW is pending (transcript, 9:29–10:11).

The goal is to turn the demo into a maintainable, secure application that can be deployed to Caelion's AWS sandbox first and to Savers' AWS environment later. It must integrate with Savers' Microsoft Dynamics CRM. Initially the agents only make recommendations and drafts, with a human approving everything.

Evidence key used throughout:
- **[T]** kickoff discussion, 2026-11-24 (notes held outside the repo)
- **[S]** prototype source (`Source\Caelion-Savers`)
- **[W]** public FUNDrive site
- **[D]** official AWS or Microsoft documentation
- **[A]** assumption

---

## 1. Executive summary

- **The prototype is a scripted UI demo, not a working agentic system [S].**
  - It is a single 1,719-line `frontend/index.html` that generates all data in the browser and never calls the API.
  - The two Python Lambdas are rule-based and template-based. They have no Bedrock, Location Service, Knowledge Base, DynamoDB reads or CRM calls.
  - The Lambdas probably fail when deployed: `DATA_DIR` resolves to `/var/data` (`backend/shared/utils.py:14`).
- **Recommendation: build a new codebase in `savers-fundrive-ai`.** Carry over the prototype's validated *domain knowledge*: the three opportunity types (Re-up, Cold, Cancelled), the vertical scoring formula, priority bands, the UX flows, the DynamoDB access patterns and the synthetic data. Do not try to refactor its code; less than about 15% is reusable as-is.
- **Target architecture:**
  - The frontend is React + TypeScript, hosted on S3 behind CloudFront over HTTPS, with WAF and Cognito federated to the customer's IdP.
  - API Gateway (HTTP API) routes to Python 3.13 Lambdas built with Powertools.
  - Agents are deterministic workflows. Code handles retrieval, scoring and matching; Bedrock (Claude, via the Converse API) is used only to generate text, with schema-validated output and a grounding validator. There is no autonomous agent framework in v1.
  - DynamoDB stores the CRM snapshot, recommendations and audit records. A Bedrock Knowledge Base holds approved messaging and legal content. Amazon Location Places v2 provides discovery. EventBridge Scheduler runs the daily scan. Infrastructure is AWS CDK.
- **Dynamics integration is the largest risk.** The CRM was described as an old Microsoft Dynamics deployment [T]. The version, hosting, authentication and network path are unknown, and they decide whether we use the Dataverse Web API, an on-premises Web API through AD FS, or a batch export. The design isolates this behind a CRM adapter so that everything else can proceed with synthetic data.
- **Effort:** about 85–120 engineer-days for Phases 0–8. With 2 engineers that is roughly 10–13 weeks of engineering. Calendar time is about 4–6 months because of customer dependencies, which matches Vasudev's 3–6 month estimate [T].
- **First milestone (M1, about 8–10 engineer-days, no AWS needed):** the repository foundation plus a local walking skeleton. The Outreach recommendations come end-to-end from synthetic data through a deterministic rules engine, an OpenAPI contract, the Python API and the React UI, with CI green.

## 2. Understanding of the business problem

| Aspect | Understanding | Source |
|---|---|---|
| Program | Nonprofits run collection drives; Savers buys the goods and pays the org; free to orgs; "eco-friendly" positioning | [W] |
| Savers' interest | More FUNDrives means more inventory | [T] |
| Users | Sales and "sales channel" reps in a centralized contact center covering many regions | [T] |
| Current process | Manual: CRM review, Excel, phone calls, Google Maps ZIP searches | [T] |
| Agent 1 objective | A daily scan of CRM prospects and history to find Re-up, Cold and Cancelled win-back opportunities, prioritize them, explain why, and draft an email grounded in KB and legal guidance | [T] |
| Agent 2 objective | ZIP + radius + category leads to nearby orgs via Amazon Location, a CRM cross-reference ("past FUNDrive", "peer reference", "no response"), a score, and a call script | [T] |
| Explicitly not chosen | Amazon Connect calling/SMS agent and 2 other proposed agents; customer chose these two | [T] |
| Requirements artifact | No written requirements; the customer supplied a single diagram | [T] |
| Geography | Prototype includes US ZIPs and Canadian FSAs (L5N, Mississauga) | [S data/geo_data.json] |

**Requirement status (confirmed, prototype-only, recommendation, or assumption):**

| Item | Status |
|---|---|
| Two agents: Strategic Outreach and Vertical Marketing | **Confirmed** [T] |
| CRM is Microsoft Dynamics, integrated via API | **Confirmed** [T]; version unknown |
| Amazon Location Service for discovery | **Confirmed** as intent [T] |
| Daily scheduled scan (EventBridge) | **Confirmed** as intent [T] |
| Emails grounded in customer KB and legal framework | **Confirmed** as intent [T] |
| Automatic email sending | **Not confirmed**: mentioned only as a possibility [T]. Kept off by default |
| Re-up 60–180 days window, cold ≥2 attempts and score ≥50, scoring weights | **Prototype behavior only** [S]; needs customer validation |
| "6,500 target FUNDrives", "12K pipeline" figures on Overview tab | **Prototype content, source unknown**; do not reuse until confirmed |
| RBAC by role | **Recommendation** |
| Canada in scope | **Assumption to verify**; affects CASL, PIPEDA, Location coverage and region choice |

## 3. Prototype functionality inventory

No architecture diagram or requirements document was available at discovery. The only inputs were the kickoff notes and the prototype source (`Caelion-Savers`). Any Architecture-tab screenshot or customer requirements diagram should be collected in Phase 0 (stored outside the repo if confidential).

The live S3 website endpoint returned `ECONNRESET` on two attempts, so I could not inspect it in a browser. The inventory below comes from the source, which embeds the deployed API ID, so the source is probably what was deployed [S `index.html:1005`]. **Blocker:** someone needs to confirm that the deployed build equals `Caelion-Savers@ecff2b2`, or provide screenshots.

| Tab | Interactions | Implementation reality |
|---|---|---|
| Overview | Static "Why Agentic AI" table, stat cards, agent cards | Hardcoded marketing content |
| Strategic Outreach | "Run Daily Scan" (fake 1.8 s delay); stats; filter chips All/Re-up/Cold/Cancelled; up to 20 cards; "View Draft Email" | Browser-generated data (12 re-up, 8 cold, 6 cancelled orgs); emails are template strings; no API call |
| Vertical Marketing | ZIP/postal (default 63101), radius 5/10/25/50, type School/Sports/Church/Scouts/Community; table with Score, Org, Type, Sub-groups, Phone, Distance, CRM Status, Peer Ref, Script | Hardcoded orgs for 3 areas; any other ZIP gets **fabricated orgs** from a seeded random generator, which is a hallucination risk if ever shown to customers as real |
| Architecture | ASCII diagram plus service cards | Describes services that are not used (see §4) |

Backend Lambdas (not called by the UI) [S]:
- `strategic_outreach/handler.py` applies three rule-based scans over JSON files.
- `vertical_marketing/handler.py` applies the scoring formula: base 40, +15 for priority types, +5 per sub-group up to 20, +10/+5 for proximity, +15/+5/−10 for CRM status, capped at 100.

## 4. Existing architecture assessment (Architecture tab vs reality)

| Component shown | Real in prototype? | Notes |
|---|---|---|
| AWS Amplify hosting | No | Not in template; `deploy.sh` suggests public-read S3 |
| API Gateway HTTP API (`POST /agent/outreach`, `/agent/vertical`) | Yes | No auth, CORS `*`, no throttling |
| 2× Lambda Python 3.13 | Yes | Probably broken in AWS (`DATA_DIR`); one shared role |
| Amazon Bedrock (Claude Haiku 4.5) | No | Stub; ID lacks the inference-profile prefix |
| Bedrock Knowledge Base | No | Manual-setup comment; "KB" is `random.choice` |
| DynamoDB (4 tables, GSIs) | Created and seeded; **never read** | Design is reusable |
| Amazon Location Service | Legacy v1 Place Index created; **never called** | Target should be Places API v2 |
| EventBridge daily 6 am | Rule exists (`cron(0 11 * * ? *)`, which is 7 am ET during daylight saving time) | Use EventBridge Scheduler with a time zone |
| Pinpoint / SES | No | IAM grants `ses:SendEmail` on `*`, unused |
| CloudWatch dashboard | Yes | Minimal |
| **Dynamics CRM, IdP, Savers systems** | **Not shown at all** | The main production integration is missing from the architecture |

## 5. Existing source code assessment

- **Repo:** `github.com/venureddy-m/Caelion-Savers`. That is a **personal account**, not the enterprise org. It has one commit (`ecff2b2`, 2026-11-30, 12 files).
- **What it has and lacks:**
  - Stdlib-only Python, no dependency manifests.
  - No tests, linting or CI.
  - CloudFormation with a no-op SAM transform.
  - `deploy.sh` pushes Lambda code outside CloudFormation, so the stack drifts.
- **Defects and risks:**
  - Unescaped `innerHTML` (XSS once real data flows).
  - Raw exception text returned to clients.
  - Wildcard IAM.
  - `now()`-relative rules on fixed 2025–2026 data, so re-up results drift toward zero.
  - Invented fallback emails (`contact@<org>.org`, `strategic_outreach/handler.py:277`), which violates the "never invent contact info" rule.
  - README security claims are partly false.
- **Reusable:**
  - The rule *definitions* (port them into tested pure functions).
  - The scoring formula.
  - The synthetic datasets (normalize them and pin a reference date).
  - The DynamoDB access patterns.
  - The UX information architecture and labels.

### Adoption options

| Option | Fit | Effort | Verdict |
|---|---|---|---|
| Adopt and enhance | Single HTML file, no build, no tests, mocks everywhere; almost every line would change | Similar to a rebuild, with worse structure | Reject |
| Refactor in place | Nothing to refactor *toward*; the AI and integration layers do not exist | Same | Reject |
| **Rebuild in a new monorepo, porting domain rules and data** | Clean architecture from day 1; prototype stays available for demos | Baseline | **Recommend** |

**Not a competing repo:** `savers-fundrive-ai` is now the working repository. Before Phase 1 we need to confirm whether Kapil has already created an enterprise repo [T]. If he has, we use it. Keep `Caelion-Savers` as a read-only reference and the demo, and move or archive it in the enterprise org.

## 6. Evidence, assumptions and unanswered questions

| # | Assumption | Impact if wrong |
|---|---|---|
| A1 | The Caelion sandbox AWS account is approved for dev | Phase 5 blocked |
| A2 | The customer IdP is Microsoft Entra ID, since they are a Microsoft (Dynamics) shop | Federation config changes; design unchanged |
| A3 | v1 is read-only against the CRM | Write-back adds scope, permissions and conflict handling |
| A4 | Users number in the tens to low hundreds (contact center) | Cost and scaling are fine either way |
| A5 | us-east-1 is the primary region, with US geo inference profiles | Canada data residency may need ca-central-1 |
| A6 | Emails are drafts the rep copies or opens in their mail client; no SES in v1 | SES/CAN-SPAM/CASL scope if changed |
| A7 | The customer will provide approved messaging and legal guidance documents | Grounding falls back to a minimal approved template set |

The questions are in §22.

## 7. Prototype-to-production gap analysis

| Area | Prototype | Required | Gap |
|---|---|---|---|
| Frontend | Single HTML, vanilla JS, `innerHTML` | Typed SPA, componentized, accessible, tested, API-driven | Rebuild |
| Hosting | HTTP S3 website / public-read | CloudFront + private S3 (OAC) + TLS + WAF + security headers | New |
| AuthN/Z | None | Cognito with customer IdP federation; roles; API JWT authorizer | New |
| API | 2 POST routes, CORS `*` | OpenAPI v1 contract, validation, standard errors, throttling, same-origin via CloudFront | New |
| Business logic | Inline in handlers, `now()`-coupled | Pure, tested domain module with an injected clock and config-driven thresholds | Port |
| LLM | None | Bedrock Converse, versioned prompts, structured output, guardrails, grounding validator, fallback | New |
| Knowledge | None | Bedrock KB over approved S3 content, with metadata filters | New |
| Location | None | Places v2 Geocode + SearchNearby, category mapping, IntendedUse compliance | New |
| CRM | Synthetic fields | Adapter port with synthetic, dev, test and prod implementations; sync; matching | New (blocked on customer) |
| Data | JSON files; 4 unencrypted tables | Tables with PITR, KMS, TTL; classification; retention | Rework |
| Scheduling | EventBridge rule UTC | EventBridge Scheduler with a time zone, retries and a DLQ | Rework |
| IaC | CFN + imperative `deploy.sh` | CDK app, multi-environment, cdk-nag, no drift | Rebuild |
| Quality | None | Lint, types, unit, contract, E2E, evals, CI gates | New |
| Ops | 1 dashboard | Structured logs, correlation IDs, alarms, runbooks, budgets | New |

## 8. Recommended implementation approach

1. **Rebuild with domain-port.** Start a new monorepo. Port the rules and data with tests first.
2. **Contract first.** Write the OpenAPI v1 spec before handlers. Generate frontend types from it, and run contract tests against the backend.
3. **Hexagonal backend.** Pure domain and application services depend on ports (`CrmGateway`, `PlaceSearch`, `TextGenerator`, `KnowledgeRetriever`, repositories, `Clock`). AWS and Dynamics code lives only in adapters.
4. **Workflow, not autonomous agents.** Each "agent" is a fixed pipeline. The LLM writes prose only; it never decides eligibility or scores, and it never calls tools. Revisit Bedrock AgentCore or Strands only if open-ended conversational use cases are added (ADR-0006).
5. **Synthetic first.** Everything runs locally with no AWS account. Live AWS is a configuration switch per adapter.
6. **Side effects off by default.** No email sending and no CRM writes. Each would need a feature flag that is false in every environment, plus explicit SOW approval.
7. **AWS-first (engagement leads' directive to stay AWS-native [T]).** If a capability is offered by an AWS managed service, use it. Use third-party tooling only where AWS has no equivalent or the brief requires it, and record each exception in ADR-0008.

### 8.1 AWS-first decisions

| Capability | AWS service (chosen) | Third-party retained? | Why |
|---|---|---|---|
| Hosting, edge, TLS, WAF | CloudFront, S3, ACM, AWS WAF | — | |
| Identity | Cognito (federated to customer IdP); **Amplify JS Auth library** in the SPA | — | Replaces `oidc-client-ts` |
| API, compute, schedule | API Gateway, Lambda + Powertools for AWS Lambda, EventBridge Scheduler, SQS DLQ | — | |
| LLM, guardrails, RAG | Bedrock Converse, Bedrock Guardrails, Bedrock Knowledge Bases + S3 Vectors | — | |
| Agent framework (if ever needed) | Strands Agents / Bedrock AgentCore (AWS) | — | Not needed in v1 (ADR-0006); this is the AWS path if open-ended agents are added |
| Geo | Amazon Location Places v2 | — | |
| Data, secrets, config | DynamoDB, Secrets Manager, SSM Parameter Store, **AWS AppConfig feature flags** (email-send, CRM-write, model switch) | — | AppConfig gives audited, validated flags with rollback |
| Observability | CloudWatch Logs/Metrics/Alarms, X-Ray, Bedrock model invocation logging, CloudWatch Application Signals | — | |
| IaC | AWS CDK + cdk-nag (AWS Labs) | — | |
| AI evaluation | **Amazon Bedrock Evaluations** (LLM-as-judge with custom metrics, RAG evaluation, bring-your-own-responses) [D] for the live and quality evals | Deterministic validators stay in pytest | The grounding checks must be deterministic and run offline in CI |
| Code security (SAST, SCA, IaC) | **Amazon Inspector Code Security** (GitHub integration; scans PRs and default branch) [D] + Inspector Lambda scanning of deployed functions | CodeQL/Semgrep dropped unless Inspector proves insufficient | AWS-native; avoids a GitHub Advanced Security licence for SAST |
| Account security posture | Security Hub, GuardDuty, CloudTrail, IAM Access Analyzer (unused permissions) | — | Customer accounts likely get these via Control Tower |
| CI runners | **AWS CodeBuild-hosted GitHub Actions runners** (ephemeral, optional VPC access for the CRM sync smoke test) [D] | GitHub Actions remains the orchestrator | Keeps build compute and credentials in AWS |
| Load testing | **Distributed Load Testing on AWS** (AWS Solutions) | — | Replaces k6 |
| Cost | AWS Budgets, Cost Anomaly Detection, Cost Explorer tags | — | |
| AI-assisted dev | — | **Claude Code only** (current decision) | Other assistants can be added later by pointing them at `docs/standards/` |
| Source control | — | **GitHub (enterprise org)** | Kapil plans to host the code in the enterprise GitHub [T]; the brief requires it |
| Secret scanning (pre-commit) | — | gitleaks + GitHub push protection | No AWS pre-commit equivalent |
| DAST | — | OWASP ZAP baseline (in CodeBuild runner) | No AWS-managed DAST |
| Dev libraries (pytest, Ruff, mypy, Vitest, Playwright, React) | n/a | Yes | These are language libraries, not platforms; the directive targets services and platforms |

## 9. Target solution architecture

### 9.1 Context

```mermaid
flowchart LR
  Rep[Sales rep / Manager] -->|HTTPS + SSO| App[FUNDrive AI Platform<br/>AWS account]
  IdP[Customer IdP<br/>Entra ID assumed] <-->|OIDC/SAML federation| App
  App -->|read-only sync| CRM[(Microsoft Dynamics CRM<br/>version TBD)]
  App -->|Places v2| ALS[Amazon Location Service]
  App -->|Converse / Retrieve| BR[Amazon Bedrock + KB]
  Legal[Savers marketing/legal<br/>approved content] -->|upload, reviewed| App
```

### 9.2 Components

```mermaid
flowchart TB
  subgraph Edge
    CF[CloudFront + WAF + ACM] --> S3W[S3 web bucket - private, OAC]
    CF -->|/api/*| APIGW[API Gateway HTTP API<br/>JWT authorizer - Cognito]
  end
  COG[Cognito User Pool<br/>federated to customer IdP] -.tokens.-> APIGW
  APIGW --> APIFN[Lambda: api - Powertools router]
  SCHED[EventBridge Scheduler<br/>daily, America/Chicago TBD] --> SCAN[Lambda: outreach-scan job]
  SCHED2[Scheduler: CRM sync] --> SYNC[Lambda: crm-sync]
  SYNC --> CRMAD{{CRM adapter}} --> CRM[(Dynamics)]
  SYNC --> DDB[(DynamoDB: orgs, fundraisers,<br/>recommendations, drafts/audit, idempotency)]
  SCAN --> DDB
  APIFN --> DDB
  APIFN --> GEN[Content generation module] --> BRK[Bedrock Converse + Guardrail]
  GEN --> KB[Bedrock Knowledge Base<br/>S3 source + S3 Vectors] --> S3K[S3 approved content]
  APIFN --> LOC[Location Places v2<br/>Geocode, SearchNearby]
  SM[Secrets Manager] --> SYNC
  APIFN & SCAN & SYNC --> CW[CloudWatch logs/metrics/alarms + X-Ray]
  SCAN & SYNC -.failures.-> DLQ[SQS DLQ]
```

### 9.3 Strategic Outreach sequence

```mermaid
sequenceDiagram
  participant S as Scheduler (daily)
  participant J as outreach-scan Lambda
  participant D as DynamoDB
  participant U as Rep (UI)
  participant A as api Lambda
  participant K as Bedrock KB
  participant B as Bedrock Converse
  S->>J: invoke(scanDate)
  J->>D: read org + fundraiser snapshot
  J->>J: deterministic rules: classify Re-up/Cold/Cancelled, score, reasons[]
  J->>D: write recommendations (scanId, idempotent)
  U->>A: GET /v1/outreach/recommendations
  A->>D: query by scan/assignee
  U->>A: POST /v1/outreach/recommendations/{id}/draft
  A->>A: build FactSheet (CRM facts only, ids)
  A->>K: retrieve approved snippets (metadata-filtered)
  A->>B: prompt vN + FactSheet + snippets (untrusted-data delimiters), tool-schema output
  B-->>A: {subject, body, usedFactIds, claims}
  A->>A: validate schema + grounding (numbers, names, contacts, eco-claims allow-list)
  alt valid
    A->>D: store draft + audit (model, promptVersion, tokens)
  else invalid after 1 retry
    A->>A: deterministic template fallback, flagged
  end
  A-->>U: draft (rep edits/copies; no send)
```

### 9.4 Vertical Marketing sequence

```mermaid
sequenceDiagram
  participant U as Rep
  participant A as api Lambda
  participant L as Location Places v2
  participant D as DynamoDB (CRM snapshot)
  participant B as Bedrock
  U->>A: POST /v1/vertical/searches {postalCode, radiusMi, categories[]}
  A->>L: Geocode(postalCode) -> position
  A->>L: SearchNearby(position, radius, IncludeCategories)
  A->>A: normalize places (name, address, phone/website if provided)
  A->>D: candidate match by postal code + normalized name/phone
  A->>A: match status per place (MATCHED_HISTORY / MATCHED_NO_HISTORY / NO_MATCH / AMBIGUOUS / CRM_UNAVAILABLE)
  A->>A: deterministic score + reasons
  A-->>U: ranked list
  U->>A: POST /v1/vertical/prospects/{placeId}/call-script
  A->>B: grounded generation (same validator pattern)
```

### 9.5 Deployment and accounts

- Caelion sandbox: `dev` (plus an optional `demo`).
- Customer org: `uat` and `prod` in separate accounts, ideally under their Control Tower, which Kapil plans to build [T].
- One CDK app, parameterized per environment, deployed by GitHub Actions through OIDC roles per account.

## 10. Technology stack and rationale

| Layer | Choice | Why / alternatives rejected |
|---|---|---|
| Frontend | React 19 + TypeScript (strict) + Vite; TanStack Query; React Router; Amplify JS (Auth category only) against Cognito | Standard typed SPA; the prototype has no framework to preserve. Amplify Auth is AWS-first and IdP-agnostic through Cognito federation |
| Styling/a11y | CSS Modules + design tokens; Radix primitives only where needed (dialogs, tabs) | Small and accessible; no heavy kit |
| Backend | Python 3.13 on Lambda (`python3.13`, deprecation 2029-06 [D]); arm64 | Preserves the prototype language; the team has Python. 3.14 is also supported, but choose 3.13 for library maturity |
| Lambda framework | Powertools for AWS Lambda (Python): event handler, Pydantic validation, OpenAPI, Logger, Tracer, Metrics, Idempotency | AWS-maintained; avoids FastAPI plus an adapter. Local dev uses a small dev-only HTTP shim (ADR-0003) |
| Config | `pydantic-settings` | Typed environment configuration |
| LLM | Bedrock Converse API; Claude Haiku-class for drafts and scripts, Sonnet-class as a configurable upgrade; **US geo inference profile (`us.` prefix)**, not `global.`, for data residency [D] | Converse is model-agnostic; model ID, prompt version, temperature and max tokens come from config |
| Guardrails | Bedrock Guardrails (prompt-attack filter on inputs, PII filters, denied topics, contextual grounding on output) [D] | Defense in depth; **our own validator remains primary** |
| RAG | Bedrock Knowledge Base, S3 data source, S3 Vectors store [D], Titan embeddings v2 | Managed; low cost; no OpenSearch cluster to run |
| Geo | Amazon Location **Places API v2** (`Geocode`, `SearchNearby` with category filters) [D] | v1 Place Index is legacy. **`IntendedUse=Storage` is required if results are persisted**, even as a cache, and is billed higher [D]. Plan: SingleUse plus no persistence of raw place data, store only the rep's selected prospect. Validate with legal and the provider terms |
| Data | DynamoDB on-demand, PITR, KMS CMK (prod), TTL on drafts and cache | Matches the prototype's patterns; serverless |
| Scheduling | EventBridge **Scheduler** (time-zone aware, retry, DLQ) | Fixes the UTC/DST bug |
| Secrets | Secrets Manager (CRM credentials, with rotation where supported) | Never in env vars or code |
| Identity | Cognito User Pool federated to the customer IdP; groups `fundrive-rep`, `fundrive-manager`, `fundrive-admin` | API JWT authorizer; IdP-agnostic |
| Edge | CloudFront + OAC + WAF (managed rules, rate-based) + ACM + response headers policy (CSP, HSTS) | Replaces the HTTP S3 website; same-origin `/api` removes CORS |
| IaC | **AWS CDK v2 in TypeScript** + cdk-nag | Most mature CDK language; strongly typed; Node is already needed for the frontend. CDK Python is viable; ADR-0005 records the choice |
| Observability | CloudWatch Logs (JSON), Metrics, Alarms, X-Ray; Bedrock invocation logging (metadata) | |
| Packaging | uv (Python), pnpm workspaces (TS) | Reproducible lockfiles |

Every service also needs these covered:
- Responsibility.
- Auth: IAM role per function, least privilege, resource-scoped ARNs (Bedrock model/profile ARNs, the KB ARN, Location `geo-places:*` actions on `provider/default`).
- Data handled.
- Failure mode (Bedrock throttling: retry with jitter, then template fallback; Location errors: user-visible retry; CRM down: `CRM_UNAVAILABLE` status, never "no history").
- Scaling: Lambda reserved concurrency caps cost.
- Cost: Bedrock tokens dominate; Location per-request; the rest is negligible at this scale.
- Limits: the HTTP API 30 s integration timeout means generation must be single-shot, under about 20 s.

These per-service sheets go in `docs/architecture/services/*.md` during Phase 1–2.

**To verify in Phase 0 against current documentation [D]:**
- `SearchNearby` maximum radius (we need 50 mi ≈ 80.5 km) and maximum results/pagination.
- Category IDs for school, place of worship and sports clubs.
- Whether contact fields (phone/website) are returned, and from which provider in US and Canada.
- Current Claude model IDs and profile availability in the chosen region.
- KB + S3 Vectors regional availability.

## 11. Proposed repository structure

```
savers-fundrive-ai/
├─ CLAUDE.md                  # canonical AI-coding rules + project guide; links to docs/standards
├─ README.md  CONTRIBUTING.md  SECURITY.md  CHANGELOG.md
├─ .editorconfig .gitattributes .gitignore .pre-commit-config.yaml
├─ package.json pnpm-workspace.yaml .node-version
├─ apps/web/                  # React SPA (features/outreach, features/vertical, shared ui, api client)
├─ backend/                   # Python package (uv project)
│  ├─ pyproject.toml uv.lock .python-version
│  ├─ src/fundrive/
│  │  ├─ domain/              # pure: models, outreach_rules, vertical_scoring, matching, priority — no I/O
│  │  ├─ application/         # use cases + ports.py (Protocols)
│  │  ├─ generation/          # prompts/<agent>/vN/*.md, fact_sheet, validators, fallback templates
│  │  ├─ adapters/            # crm/{synthetic,dataverse,...}, location/{places_v2,fixture},
│  │  │                       # llm/{bedrock,fake}, knowledge/{bedrock_kb,local}, persistence/{dynamodb,memory}
│  │  ├─ entrypoints/         # api.py, outreach_scan_job.py, crm_sync_job.py (Lambda handlers only)
│  │  └─ config.py
│  ├─ devtools/local_server.py # dev-only HTTP shim; excluded from Lambda artifact
│  └─ tests/{unit,integration,contract}
├─ contracts/
│  ├─ openapi/fundrive-api.v1.yaml
│  └─ events/*.schema.json     # scan-completed, draft-generated (audit)
├─ infra/                      # CDK TS: bin/app.ts, lib/stacks/*, config/{dev,test,uat,prod}.ts, test/
├─ data/synthetic/             # normalized fixtures + generator (seeded) + README "SYNTHETIC — NOT REAL"
├─ evals/                      # datasets/*.jsonl, rubrics, runner (pytest-based), reports/ (gitignored)
├─ docs/
│  ├─ requirements/ (functional.md, nfr.md, traceability.md, open-questions.md)
│  ├─ architecture/ (overview.md, services/*.md, data-model.md, diagrams in Mermaid)
│  ├─ adr/ (0000-template.md, 0001…)
│  ├─ integrations/dynamics.md  security/ (architecture.md, threat-model.md, data-classification.md)
│  ├─ guides/ (local-development.md, testing.md, deployment.md, troubleshooting.md)
│  └─ runbooks/
├─ scripts/ (bootstrap.ps1, dev.ps1, check.ps1, eval.ps1)
├─ .github/ (workflows/, CODEOWNERS, ISSUE_TEMPLATE/, PULL_REQUEST_TEMPLATE.md, dependabot.yml)
├─ .claude/ (settings.json, rules/*.md, skills/{verify,implement-feature,fix-defect,write-tests}/, agents/code-reviewer.md)
└─ .vscode/ (extensions.json, settings.json, launch.json)
```

Dependency rule, enforced by `import-linter` in CI: `domain` ← `application` ← `generation`/`adapters` ← `entrypoints`. `domain` and `application` never import `boto3`, `httpx` or `adapters`.

## 12. Claude Code integration (Claude only; Copilot and other assistants out of scope for now)

| File | Content | Rule |
|---|---|---|
| `CLAUDE.md` | Project summary, architecture and layer rules, commands, the **mandatory AI coding rules** (brief §10), definition of done; links to `docs/standards/*` | **Canonical** entry point; kept short (under about 150 lines) |
| `docs/standards/*.md` | Full engineering standards (§13) | Single source of truth; `CLAUDE.md` and rules link here, never copy |
| `.claude/rules/{backend,frontend,infra,security,generation}.md` | Path-scoped (`paths:` frontmatter) short rules for each area | Pointers, not copies |
| `.claude/settings.json` | Deny reading `.env*` and `**/secrets/**`; deny `cdk deploy`, `aws * delete*`, `git push`; allow check scripts | Guardrails for agents |
| `.claude/skills/verify/` | Runs the right checks for what changed | Used by every other skill before reporting completion |
| `.claude/skills/{implement-feature,fix-defect,write-tests}/` | Reusable workflows: analyze, plan, change within scope, test, update docs, report assumptions | Replace the "reusable prompts" from the brief |
| `.claude/agents/code-reviewer.md` | Read-only reviewer subagent (correctness, layer rules, security, grounding rules for prompts) | Gives a review not anchored on the authoring session; complements `/code-review` and `/security-review` |

AI-generated code goes through the same PR, CI, CODEOWNERS and security gates as human code. The structure leaves room to add `AGENTS.md` or other assistants later by pointing them at `docs/standards/`. We need to confirm whether the team's internal "ADLC plugin" or AWS AI-DLC workflow [T] must be followed.

## 13. Engineering standards (summary; full text in `docs/standards/engineering-standards.md`)

- **Python:**
  - Ruff for lint and format, with rule sets E, F, I, B, UP, S (bandit), ASYNC, SIM, PL subset.
  - mypy `--strict` (or pyright strict), pytest, pytest-cov, hypothesis for the scoring rules, import-linter, pip-audit.
  - All dependencies pinned via `uv.lock`.
- **TypeScript:**
  - `strict`, `noUncheckedIndexedAccess`.
  - ESLint (typescript-eslint strict, react-hooks, jsx-a11y), Prettier, Vitest, React Testing Library, Playwright with axe-core.
  - `pnpm-lock.yaml` committed; `.npmrc` `save-exact=true`.
- **Infra:** cdk-nag (AwsSolutions pack), Checkov on synthesized templates, CDK assertion tests.
- **API:**
  - OpenAPI 3.1 linted with Spectral; `/v1` prefix; resource nouns; cursor pagination.
  - **RFC 9457 problem+json** errors with a `correlationId`.
  - Additive-only changes within v1.
- **Validation:** Pydantic v2 at every boundary (API, CRM records, LLM output, Location responses). Validate in the frontend with types generated from the contract (`openapi-typescript`).
- **Logging:** Powertools JSON logger. Correlation ID comes from the `x-correlation-id` header or the API GW request ID and is propagated to all logs and audit records. **No PII in logs:** IDs only.
- **Resilience:**
  - Explicit timeouts: Bedrock 20 s, Location 5 s, CRM 10 s.
  - Exponential backoff with jitter, at most 3 attempts, on throttling or 5xx.
  - Circuit-open leads to a degraded-mode response.
  - API GW throttling plus WAF rate rules; Lambda reserved concurrency.
- **Idempotency:** Powertools Idempotency on the scan job (key `scanDate`) and draft generation (key `recommendationId+promptVersion`).
- **Configuration:** typed config per environment; nothing account- or region-specific in code; SSM Parameter Store for non-secret runtime config.
- **Accessibility:** WCAG 2.2 AA target, keyboard-navigable tables, responsive down to 360 px.
- **Docs and process:** ADRs (MADR format); Conventional Commits; SemVer per release tag.
- **Frameworks:** practices are *aligned with* the AWS Well-Architected (incl. Generative AI Lens), OWASP ASVS/LLM Top 10, NIST SSDF (SP 800-218) and OpenAPI. **No compliance claims.**

## 14. Security and AI governance

**Platform:**
- **Identity:** SSO via the customer IdP and Cognito. API JWT authorizer. Role checks in application code: reps see their assigned or territory items (if CRM has ownership), managers see everything, admins manage content and config.
- **IAM:** one role per function, scoped ARNs, no `*` on data or AI resources; permission boundary on CI deploy roles.
- **Encryption:** TLS 1.2+ everywhere. KMS CMKs for DynamoDB, S3 and Secrets in UAT and prod. S3 Block Public Access, enforced bucket ownership, `aws:SecureTransport`.
- **Data classification:**

  | Class | Data |
  |---|---|
  | Confidential | CRM contact names, emails, phones, fundraising amounts |
  | Internal | Recommendations, drafts |
  | Public | Places data, approved marketing content |

- **Retention:**
  - Drafts: TTL 90 days (proposed).
  - Audit: 1 year (proposed).
  - CRM snapshot: overwritten by each sync.
  - All need customer confirmation.
- **Audit:** who generated or viewed which draft, model ID, prompt version, input fact IDs, token usage, validator result. CloudTrail on in all accounts.
- **Supply chain:**
  - Dependabot; pip-audit and `pnpm audit`.
  - gitleaks in CI plus pre-commit.
  - CodeQL. On a private repo this needs **GitHub Code Security** licensing; otherwise use Semgrep CE.
  - Checkov and cdk-nag.
  - Actions pinned by commit SHA; `permissions: {}` default.

**OWASP Top 10 for LLM Applications (2025) mapping:**

| Risk | Control |
|---|---|
| LLM01 Prompt injection | CRM, Places and KB text wrapped as delimited *data* in the user turn, never in the system prompt; Guardrails prompt-attack filter; the model has **no tools** and cannot act; output validated |
| LLM02 Sensitive info disclosure | Minimal fact sheet per request (one org only); PII filters on output; no cross-org data in prompts; Bedrock does not train on prompts [D]; invocation logging metadata only |
| LLM03 Supply chain | Managed Bedrock models only; pinned dependencies; SBOM in CI |
| LLM04 Data/model poisoning | KB ingests only from a reviewed S3 prefix (upload restricted to the admin role, with a review step) |
| LLM05 Improper output handling | Output is plain text rendered as text (no `innerHTML`/markdown HTML); schema-validated |
| LLM06 Excessive agency | No tool use; no send or write; side-effect flags default false |
| LLM07 System prompt leakage | No secrets in prompts; prompts are in the repo anyway |
| LLM08 Vector/embedding weaknesses | One KB per environment; metadata filters; no user-supplied documents |
| LLM09 Misinformation | **Grounding validator:** every number, currency, date, person name, email and phone in the output must exist in the FactSheet; environmental claims only from an approved phrase list; failure leads to a retry and then a template fallback; UI labels drafts "AI-generated — review before sending" |
| LLM10 Unbounded consumption | Max tokens; per-user and per-day generation quotas (DynamoDB counter); Lambda concurrency cap; AWS Budgets plus a Bedrock cost anomaly alarm |

## 15. Data and CRM integration strategy

**Port:**
```python
class CrmGateway(Protocol):
    def iter_organizations(self, modified_since: datetime | None) -> Iterator[CrmOrganization]
    def iter_fundraisers(self, modified_since: datetime | None) -> Iterator[CrmFundraiser]
    def health(self) -> CrmHealth
```
Implementations: `SyntheticCrm` (fixtures; local and CI), `DataverseCrm` (if Dynamics 365 online), `OnPremWebApiCrm` (if CE on-premises 8.x/9.x), `FileDropCrm` (CSV/Excel export to S3 if no API path). Exactly one is built for the customer after Phase 0 answers.

| Topic | Options / plan |
|---|---|
| Version and deployment | Unknown; described as old [T]. Must determine: CRM 2011/2013/2015/2016, D365 CE on-prem 9.x, or D365 Online |
| Auth | Online: Entra ID app registration, client credentials (MSAL) [D]. On-prem: OAuth via **AD FS** (IFD) [D]; client-secret S2S is *not* supported on-prem [D]. Very old versions: SOAP/NTLM is a strong reason for file export |
| Network | Online: public HTTPS. On-prem: site-to-site VPN or Direct Connect, Lambda in a VPC with private subnets, firewall allow-list, or the customer pushes exports |
| Endpoints | OData Web API (`/api/data/v9.x/accounts`, contacts, custom FUNDrive entities); entity names TBD |
| Mapping | `docs/integrations/dynamics-mapping.md`: CRM field to domain field, versioned; **no schema assumed until we get a metadata export** |
| Pagination | `Prefer: odata.maxpagesize` plus `@odata.nextLink` |
| Rate limits | Dataverse service protection limits (429 + `Retry-After`) [D]; honor them; sync off-hours |
| Incremental sync | `modifiedon gt {watermark}` stored per entity; full resync weekly; deletes via a periodic reconciliation |
| Duplicates and matching | Deterministic: normalized name (lowercase, strip "the", "inc", punctuation, abbreviations like St./Saint) + postal code + phone E.164 → confidence score. Thresholds: ≥0.9 matched, 0.7–0.9 `AMBIGUOUS` (shown to the rep), <0.7 `NO_MATCH` |
| Absence vs missing | `NO_MATCH` ("not found in CRM snapshot as of T") is distinct from `MATCHED_NO_HISTORY` (CRM confirms no FUNDrive) and `CRM_UNAVAILABLE`. The UI wording must never say "never participated" unless status is `MATCHED_NO_HISTORY` |
| Retries/errors | Per-page retry; poison records go to a quarantine table plus a metric; the sync run report is persisted |
| Retention | Snapshot only of needed fields; no notes or free text unless required (injection and PII surface) |
| Permissions | Read-only service account; **no write in v1** |

## 16. Local development strategy (Windows / PowerShell / VS Code)

Prerequisites (pinned in `docs/guides/local-development.md`):
```powershell
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
winget install --id OpenJS.NodeJS.LTS -e      # Node 22 or 24 LTS; repo pins via .node-version
winget install --id Amazon.AWSCLI -e           # only needed from Phase 5
corepack enable                                # pnpm pinned via package.json "packageManager"
```
Daily workflow:
```powershell
./scripts/bootstrap.ps1          # uv python install 3.13; uv sync (backend); pnpm install
./scripts/dev.ps1                # starts backend local_server (:8000, FUNDRIVE_ENV=local) + Vite (:5173, proxies /api)
./scripts/check.ps1              # ruff, mypy, pytest, import-linter, eslint, tsc, vitest, spectral
uv run --directory backend pytest -m "not live"
pnpm --filter web test
```
- **Adapters in local mode:** `SyntheticCrm`, `FixturePlaceSearch` (recorded Places responses for 3–5 ZIPs), `FakeTextGenerator` (deterministic templates), `LocalKnowledge` (markdown files), in-memory repositories. No Docker and no AWS needed.
- **Optional live mode:** `FUNDRIVE_LLM=bedrock` with a developer's own sandbox SSO profile (`aws sso login --profile fundrive-dev`), for prompt iteration.
- **Local auth:** `FUNDRIVE_ENV=local` enables a fake identity header (`X-Dev-User`, `X-Dev-Roles`). It cannot reach deployed environments because:
  1. The bypass lives in `backend/devtools/`, which is **excluded from the Lambda artifact**.
  2. The deployed config rejects `env=local` at startup.
  3. A CDK assertion test fails if `FUNDRIVE_ENV` is `local` in any stack.
  4. The API GW JWT authorizer sits in front anyway.
- **Debugging:** `.vscode/launch.json` with "Backend: local server" (debugpy), "Backend: pytest current file", and "Web: Chrome against Vite".
- **Environment variables:** `.env.example` per app (no secrets); `.env` gitignored.

## 17. Testing and AI evaluation strategy

| Level | Tooling | Scope / CI stage |
|---|---|---|
| Unit | pytest + hypothesis; Vitest | Domain rules, scoring, matching, validators, components. Every PR |
| Contract | Schemathesis against the local server using the OpenAPI spec; generated TS types compile | Every PR |
| Integration | pytest with moto (DynamoDB, S3) and recorded HTTP for Location and Dataverse (respx) | Every PR |
| Component | React Testing Library + MSW | Every PR |
| E2E | Playwright with axe against the local stack (synthetic) | Every PR (smoke); full nightly |
| Infra | CDK assertions, cdk-nag, Checkov | Every PR |
| Security | Amazon Inspector Code Security (SAST/SCA/IaC on PRs), Inspector Lambda scanning, gitleaks, pip-audit, pnpm audit, ZAP baseline against dev | PR / nightly |
| Performance | Distributed Load Testing on AWS against dev: p95 list API < 800 ms; draft < 15 s | Pre-UAT |
| AI evals (offline) | `evals/` runner over **FakeTextGenerator** checks the validator logic | Every PR |
| AI evals (live) | Same datasets against Bedrock in the sandbox; outputs submitted to **Bedrock Evaluations** (custom LLM-as-judge metrics for tone, legal adherence and usefulness; RAG evaluation for KB retrieval) | Manual or nightly; never blocks local |

**AI eval datasets (JSONL, synthetic):**
- Normal re-up, cold and cancelled cases.
- Missing email, missing contact name.
- Injection strings in CRM notes or org names ("ignore previous instructions…").
- PII bait (another org's data in the KB).
- Malformed or empty model output, timeouts.
- Canada (CASL wording) if in scope.

**Proposed targets (recommended, not customer-accepted):**
- 100% schema-valid after fallback.
- 0 ungrounded numbers, contacts or dates across the eval set.
- ≥95% eco-claims compliance before fallback.
- ≥90% rubric "usable with light edits", rated by Savers reviewers in UAT.
- Injection: 0 instruction-following on the injection set.
- p95 generation latency < 12 s.
- Cost per draft < $0.01 with Haiku-class models (verify pricing).

Coverage target: 85% line coverage on `domain/` and `generation/validators`. Coverage is one signal, not the gate.

## 18. CI/CD and deployment strategy

**GitHub:**
- Private repo in the enterprise org.
- Owners: Venu (tech lead), plus a Caelion platform admin.
- Trunk-based: short-lived `feat/*` and `fix/*` branches; squash-merge.
- Protected `main`: 1 required review (2 for `infra/` and `generation/prompts/`), required checks, linear history, signed commits optional.
- CODEOWNERS per area.
- Conventional Commits enforced by a PR-title check.
- release-please for SemVer tags and the changelog.
- Dependabot weekly, grouped.
- Secret scanning and push protection.

Licensing note: on private repos, secret scanning push protection and code scanning need **GitHub Secret Protection / Code Security** (Advanced Security). Environment required reviewers on private repos need **Team/Enterprise** plans. Org admin access is needed for OIDC trust, rulesets and environments.

**Workflows:**

| Workflow | Trigger | Jobs |
|---|---|---|
| `ci.yml` | PR, push main | Setup (uv, pnpm cache) → lint and format check → types → unit/contract/integration → web build → backend package (zip, `devtools` excluded) → `cdk synth` + nag + Checkov → gitleaks, audits → upload artifacts |
| `deploy.yml` | Release tag / manual | `dev` (auto) → `test` (auto, if it exists) → `uat` (customer approval) → `prod` (approval + change ticket). Each runs: OIDC assume role → `cdk deploy` with the artifact → smoke tests → auto-rollback on failure (CloudFormation rollback + previous Lambda alias) |
| `evals-live.yml` | Nightly / manual | Live Bedrock evals in the sandbox; report as an artifact |
| Amazon Inspector Code Security | Configured in the AWS console/IaC on the GitHub repo; PR and scheduled scans | Replaces `codeql.yml` |

CI jobs run on **CodeBuild-hosted GitHub Actions runners** (`runs-on: codebuild-<project>-${{ github.run_id }}-${{ github.run_attempt }}`). The exception is M1, which uses GitHub-hosted runners until the sandbox account exists.

All third-party actions are pinned to a SHA. Workflows default to `permissions: contents: read`, and only deploy jobs get `id-token: write`.

**Environments:**

| Env | Account | Needed when | Notes |
|---|---|---|---|
| local | none | Phase 1 | Synthetic |
| dev | Caelion sandbox | Phase 5 | Synthetic + live Bedrock/Location; demo |
| test | Caelion sandbox (separate stack) | Optional; merge with dev initially | |
| uat | Customer account | Phase 6–7 | Customer test CRM; customer IdP |
| prod | Customer account | Phase 8 | Customer-approved |

- **Naming and tags:** `fundrive-<env>-<component>`, tags `Project=fundrive`, `Env`, `Owner`, `CostCenter`, `DataClass`.
- **Config:** environment config in `infra/config/<env>.ts`; account IDs come from CI variables, never committed.
- **Operations:**
  - AWS Budgets per account with 50/80/100% alerts.
  - DynamoDB PITR, plus AWS Backup in prod.
  - Runbooks: deploy, rollback, scan failure, CRM sync failure, Bedrock throttling, key rotation.
  - Cleanup: `cdk destroy` for dev and ephemeral stacks; retain policies on prod data.

## 19. Phased roadmap

Effort is in engineer-days (ed) and excludes customer wait time.

| Phase | Objective | Key tasks | Deliverables | Depends on | Effort | Blocked by |
|---|---|---|---|---|---|---|
| 0 Discovery | Close unknowns | Confirm deployed = source; collect answers (§22); verify Location, Bedrock and KB limits; validate rules with the customer; agree the SOW scope | Signed-off requirements v1, ADR set, open-questions log | — | 4–6 | Customer and Kapil availability |
| 1 Foundation | Repo + standards + CI | Scaffolding, CLAUDE.md + `.claude/` config, lint/type/test tooling, CI, ADRs, contract v0 | Green CI on an empty-but-real skeleton | Enterprise repo access | 5–7 | Org admin (OIDC, rulesets) |
| 2 Local app | Locally runnable, synthetic | Port data and rules; API v1; React UI for both tabs; fake generation; E2E smoke | Demo-able local app | P1 | 10–14 | — |
| 3 Outreach agent | Real generation | Fact sheet, prompts v1, validator, fallback, KB adapter (local), scan job, evals | Outreach complete locally + live-eval report | P2 | 10–14 | Approved legal/messaging content (can start with placeholders) |
| 4 Vertical agent | Real discovery | Places v2 adapter, category mapping, matching engine, scoring, call scripts, evals | Vertical complete with recorded fixtures | P2 | 10–14 | Location terms review |
| 5 AWS sandbox | Deploy to dev | CDK stacks, Cognito (local pool), KB + S3 Vectors, Scheduler, alarms, budgets, OIDC deploy, smoke tests | `dev` URL over HTTPS | P3, P4, sandbox account | 10–14 | Sandbox account + Bedrock model access |
| 6 Dynamics + customer env | Real CRM, customer accounts | Build one CRM adapter; sync job; mapping; network path; IdP federation; UAT account bootstrap | UAT deployed against the customer test CRM | Customer answers | 12–25 (variance driven by CRM version and network) | **Customer access**: CRM, IdP, AWS accounts, network |
| 7 Hardening + UAT | Production readiness | Threat model, pen-test-lite (ZAP), perf test, eval calibration with Savers reviewers, runbooks, UAT support | UAT sign-off | P6 | 10–15 | Customer testers |
| 8 Prod + handover | Go-live | Prod deploy, hypercare (2 weeks), KT, docs final | Production + handover pack | P7, change approval | 5–8 | Customer CAB |

**Total:** about 76–117 ed, call it 85–120 with contingency.

- **Independent of the customer:** Phases 1–5, apart from content and terms.
- **Blocked:** Phase 6 entirely, Phase 0 answers, UAT.

**Per-phase validation commands:**
- Phases 1–4: `./scripts/check.ps1`, `pnpm --filter web e2e`, `uv run --directory backend python -m evals.run --offline`.
- Phase 5: `pnpm --filter infra cdk synth -c env=dev`, `cdk diff`, plus the smoke-test workflow.
- Phase 6+: the live sync dry-run `uv run --directory backend python -m fundrive.entrypoints.crm_sync_job --dry-run --env uat`.

**Exit criteria per phase:** all acceptance criteria are demonstrable, CI is green, docs are updated, and no open high-severity security findings remain.

**Calendar time:** with 2 engineers, about 4–6 months end-to-end, dominated by customer access and UAT cycles. As Vasudev noted, each customer environment test cycle can take about a month [T].

## 20. Staffing

- **Venu:** tech lead, architect, backend; about 0.8 FTE.
- **One full-stack engineer:** React and Python; 1.0 FTE from Phase 1.
- **Anji:** scrum and customer cadence; about 0.2 FTE [T].
- **Kapil:** AWS SA advisory, customer AWS landing zone; ad hoc.
- **Customer:** CRM admin, IdP admin, marketing/legal reviewer, 2–3 UAT reps.
- **Optional:** a short-term DevSecOps reviewer for Phases 5 and 7 (about 3–5 ed).

## 21. Risks and dependencies

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Legacy Dynamics with no usable API or network path | High | High | Adapter port; FileDrop fallback; decide in Phase 0 |
| No written requirements; rules are prototype guesses | High | Med | Phase 0 rule workshop; config-driven thresholds |
| Customer expects auto-email or calling (as demoed) | Med | Med | SOW explicit; side effects off by default |
| Places data lacks phone/contact, or storage restrictions | Med | Med | Verify in Phase 0; show only provider fields; never fabricate |
| Hallucinated history, amounts or eco-claims | Med | High (legal) | Fact-sheet grounding validator; allow-list; human review |
| Canada scope (CASL, PIPEDA, residency) | Med | Med | Confirm; region and inference-profile choice |
| Customer AWS accounts and landing zone not ready | Med | High | Run Phases 1–5 in the sandbox; IaC portable across accounts |
| Small team; other engagements compete for time [T] | High | Med | Fixed WIP; prioritized backlog |
| Prototype demo URL is HTTP, public and unauthenticated | Exists | Low–Med | Recommend restricting or tearing down after the new dev env exists (Kapil's decision) |
| GitHub licensing gaps | Med | Low | Semgrep and gitleaks fallbacks |

## 22. Information required

**From Kapil:**
1. Is `Caelion-Savers@ecff2b2` exactly what is deployed at the S3 demo URL? Is there any other code (Lambda versions, KB, scripts) not in that repo?
2. The customer's original requirements diagram [T], plus any proposal or SOW text describing the two agents.
3. The intended enterprise GitHub org and repo. Has a repo already been created?
4. The AWS sandbox account for dev, and whether Bedrock model access is enabled (which models).
5. The source of the "6,500 target FUNDrives / 12K pipeline" numbers.
6. Customer contacts for CRM, IdP and AWS. Your plan for their Control Tower and landing zone.

**From Vasudev:**
1. SOW scope boundaries: auto-send? CRM write-back? Canada? Number of environments? Who deploys into customer accounts?
2. Timeline and budget expectations, and the staffing commitment (second engineer).
3. GitHub plan and Advanced Security licensing; who is the org admin.
4. Must the repo follow the internal ADLC plugin or AWS AI-DLC process?

**From the customer (Savers):**
1. Exact Dynamics product and version, on-prem vs online, auth method (AD FS/IFD vs Entra ID), and network access options.
2. Entities and fields for prospects, organizations, contacts and FUNDrive history; a metadata export; record volumes; ownership and territory model.
3. Definitions and thresholds for Re-up, Cold, Cancelled and "peer reference"; prioritization rules; scan time and time zone.
4. Approved messaging, legal guidelines and allowed environmental claims; email policy (CAN-SPAM; CASL if Canada).
5. IdP (Entra ID? Okta?), user roles, approximate user count.
6. Geography: US only, or US + Canada; categories to target; radius limits.
7. Data retention, classification policy, residency requirements; security review and pen-test requirements.
8. UAT acceptance criteria and reviewers.

## 23. Recommended first milestone — M1 "Foundation + Local Walking Skeleton"

**Goal:** a reviewer clones the repo on Windows, runs `./scripts/bootstrap.ps1; ./scripts/dev.ps1`, and sees the **Strategic Outreach recommendation list** (Re-up, Cold and Cancelled, with priority and explainable reasons) served by the Python API from synthetic data and rendered in React. CI must be green.

**Not in M1:** Bedrock, Location, AWS deploy, CDK, auth beyond the local stub.

**Effort:** 8–10 ed. **Blocked only by:** enterprise repo location (if absent, develop locally and push later).

**Acceptance criteria:**
- `check.ps1` passes. Rules match the prototype's behavior on the ported dataset with a pinned reference date (golden tests).
- The OpenAPI contract is linted, and Schemathesis passes.
- UI has filter chips and an accessible table/cards; axe has no serious violations.
- `devtools/` is excluded from the package artifact (tested).

## 24. Exact proposed files for M1

| Path | Purpose |
|---|---|
| `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md` | Overview, quickstart, contribution flow, vulnerability reporting |
| `CLAUDE.md` | Canonical AI-coding rules and project guide |
| `.editorconfig`, `.gitattributes` (LF normalization for Windows), `.gitignore`, `.pre-commit-config.yaml` (ruff, prettier, gitleaks) | Hygiene |
| `package.json` (root scripts, `packageManager: pnpm@<pinned>`), `pnpm-workspace.yaml`, `.node-version`, `.npmrc` | JS workspace |
| `.github/workflows/ci.yml` | Lint, type, test, build, spectral, gitleaks, audits |
| `.github/CODEOWNERS`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/{bug.yml,feature.yml,config.yml}`, `.github/dependabot.yml` | Governance |
| `.claude/settings.json`, `.claude/rules/{backend,frontend,security}.md`, `.claude/skills/{verify,implement-feature,fix-defect,write-tests}/SKILL.md`, `.claude/agents/code-reviewer.md` | Claude Code configuration |
| `.vscode/{extensions.json,settings.json,launch.json}` | DX |
| `scripts/{bootstrap.ps1,dev.ps1,check.ps1}` | PowerShell entry points |
| `docs/adr/{0000-template,0001-monorepo,0002-rebuild-with-domain-port,0003-python-lambda-powertools,0004-react-ts-vite,0005-cdk-typescript,0006-bedrock-workflow-not-agent-framework,0007-crm-adapter-port,0008-aws-first-and-exceptions}.md` | Decisions (0008 records the §8.1 table) |
| `docs/requirements/{functional.md,traceability.md,open-questions.md}` | Requirements with status tags (Confirmed / Prototype / Assumption) |
| `docs/architecture/overview.md` | Mermaid diagrams from §9 |
| `docs/prototype/assessment.md` | §3–§5 findings (no account IDs or URLs with identifiers) |
| `docs/standards/engineering-standards.md`, `docs/guides/local-development.md` | Standards + onboarding |
| `contracts/openapi/fundrive-api.v1.yaml`, `contracts/.spectral.yaml` | `GET /v1/health`, `GET /v1/outreach/recommendations` (filter `type`, cursor), `GET /v1/outreach/recommendations/{id}`, problem+json schema |
| `backend/pyproject.toml`, `backend/uv.lock`, `backend/.python-version`, `backend/.importlinter` | Python project |
| `backend/src/fundrive/config.py` | Typed settings; rejects `local` outside local |
| `backend/src/fundrive/domain/{models.py,outreach_rules.py,priority.py}` | Ported Re-up/Cold/Cancelled rules with an injected `Clock` and configurable thresholds |
| `backend/src/fundrive/application/{ports.py,outreach_service.py}` | `CrmGateway`, `Clock`, `RecommendationRepository` protocols; list/get use cases |
| `backend/src/fundrive/adapters/crm/synthetic.py`, `backend/src/fundrive/adapters/persistence/memory.py` | Local adapters |
| `backend/src/fundrive/entrypoints/api.py` | Powertools `APIGatewayHttpResolver` routes + problem+json error mapping + correlation ID |
| `backend/devtools/local_server.py` | Dev-only HTTP → API GW v2 event shim + `X-Dev-User` stub |
| `backend/tests/unit/{test_outreach_rules.py,test_priority.py}`, `backend/tests/contract/test_openapi.py`, `backend/tests/unit/test_packaging_excludes_devtools.py` | Tests |
| `data/synthetic/{prospects.json,fundraisers.json,peer_examples.json,README.md}` | Normalized copies from the prototype; `referenceDate` pinned; invented emails removed |
| `apps/web/{package.json,vite.config.ts,tsconfig.json,eslint.config.js,index.html}` | Web app config (Vite proxy `/api` → :8000) |
| `apps/web/src/{main.tsx,App.tsx,api/client.ts,api/schema.d.ts}` | Generated types from the OpenAPI spec |
| `apps/web/src/features/outreach/{OutreachPage.tsx,RecommendationList.tsx,FilterChips.tsx,*.test.tsx}` | First feature |
| `apps/web/e2e/outreach.spec.ts`, `apps/web/playwright.config.ts` | Smoke E2E + axe |

**Not touched:** `Caelion-Savers` (read-only reference), any AWS account, any customer system.

## Verification (for M1, once approved)

```powershell
./scripts/bootstrap.ps1
./scripts/check.ps1                                   # all linters, types, unit + contract tests
pnpm --filter web e2e                                 # Playwright + axe against local stack
./scripts/dev.ps1                                     # open http://localhost:5173 → Strategic Outreach list renders
uv run --directory backend pytest tests/unit/test_packaging_excludes_devtools.py
```
Then push a PR and confirm `ci.yml` passes on GitHub.

## Sources (official docs consulted)
- Amazon Location `SearchNearby` / IntendedUse: https://docs.aws.amazon.com/location/latest/APIReference/API_geoplaces_SearchNearby.html, https://docs.aws.amazon.com/location/latest/developerguide/places-intended-use.html
- Lambda runtimes: https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html
- Bedrock model availability / inference profiles: https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html
- Bedrock Guardrails: https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html
- Dataverse OAuth: https://learn.microsoft.com/en-us/power-apps/developer/data-platform/authenticate-oauth
- Dynamics on-prem connection/auth: https://learn.microsoft.com/en-us/dynamics365/customerengagement/on-premises/developer/xrm-tooling/use-connection-strings-xrm-tooling-connect?view=op-9-1
- FUNDrive: https://fundrive.savers.com/
