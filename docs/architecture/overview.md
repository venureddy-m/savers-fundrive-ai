# Architecture overview

Status: target architecture. Currently implemented: the backend API skeleton and the web shell (local only). Decisions: see [ADRs](../adr/). The full rationale, service-by-service considerations and roadmap are in the [implementation plan](../plan/implementation-plan.md).

Diagrams are Mermaid. They render on GitHub and in VS Code with the Markdown preview.

## Context

```mermaid
flowchart LR
  Rep[Sales rep / Manager] -->|HTTPS + SSO| App[FUNDrive AI Platform<br/>AWS account]
  IdP[Customer IdP] <-->|OIDC/SAML federation| App
  App -->|read-only sync| CRM[(Microsoft Dynamics CRM<br/>version TBD)]
  App -->|Places v2| ALS[Amazon Location Service]
  App -->|Converse / Retrieve| BR[Amazon Bedrock + Knowledge Base]
  Content[Approved marketing / legal content] -->|reviewed upload| App
```

## Components

```mermaid
flowchart TB
  subgraph Edge
    CF[CloudFront + WAF + ACM] --> S3W[S3 web bucket - private, OAC]
    CF -->|/api/*| APIGW[API Gateway HTTP API<br/>JWT authorizer]
  end
  COG[Cognito User Pool<br/>federated to customer IdP] -.tokens.-> APIGW
  APIGW --> APIFN[Lambda: api]
  SCHED[EventBridge Scheduler] --> SCAN[Lambda: outreach-scan]
  SCHED --> SYNC[Lambda: crm-sync]
  SYNC --> CRMAD{{CRM adapter}} --> CRM[(Dynamics)]
  SYNC & SCAN & APIFN --> DDB[(DynamoDB)]
  APIFN --> GEN[Generation module] --> BRK[Bedrock Converse + Guardrails]
  GEN --> KB[Bedrock Knowledge Base<br/>S3 + S3 Vectors]
  APIFN --> LOC[Location Places v2]
  APPCFG[AppConfig flags] -.-> APIFN
  SM[Secrets Manager] -.-> SYNC
  APIFN & SCAN & SYNC --> CW[CloudWatch + X-Ray]
```

## Strategic Outreach flow

```mermaid
sequenceDiagram
  participant S as Scheduler (daily)
  participant J as outreach-scan
  participant D as DynamoDB
  participant U as Rep (UI)
  participant A as api
  participant B as Bedrock
  S->>J: invoke(scanDate)
  J->>D: read CRM snapshot
  J->>J: deterministic rules: classify, score, reasons
  J->>D: write recommendations (idempotent)
  U->>A: GET /v1/outreach/recommendations
  U->>A: POST .../{id}/draft
  A->>A: FactSheet (CRM facts only)
  A->>B: prompt vN + FactSheet + KB snippets
  B-->>A: structured draft
  A->>A: grounding validation (retry once, then template fallback)
  A-->>U: draft for review (never auto-sent)
```

## Vertical Marketing flow

```mermaid
sequenceDiagram
  participant U as Rep
  participant A as api
  participant L as Location Places v2
  participant D as DynamoDB (CRM snapshot)
  U->>A: POST /v1/vertical/searches {postalCode, radiusMi, categories}
  A->>L: Geocode + SearchNearby
  A->>D: match by postal code + normalized name/phone
  A->>A: match status + deterministic score + reasons
  A-->>U: ranked prospects
```

## Environments

| Env | Account | Purpose |
|---|---|---|
| local | none | Synthetic data, fake adapters |
| dev | Caelion AWS sandbox | Integration with real AWS services; demos |
| test | Sandbox (optional) | Merged with dev initially |
| uat | Customer AWS account | Customer test CRM + IdP |
| prod | Customer AWS account | Production |
