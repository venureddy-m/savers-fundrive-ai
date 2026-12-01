# Prototype assessment (summary)

The demo prototype (`Caelion-Savers`, a single commit dated 2026-11-30) was reviewed read-only on 2026-12-01. Environment identifiers (account IDs, API IDs, URLs) are deliberately left out of this document.

## What it is

- **Frontend:** a single `index.html` (vanilla JS) with tabs Overview, Strategic Outreach, Vertical Marketing and Architecture. All data is generated in the browser; **no API calls are made**.
- **Backend:** two Python 3.13 Lambdas (stdlib only) applying rule-based scans and f-string templates over bundled JSON.
- **Infrastructure:** CloudFormation (four DynamoDB tables, an HTTP API with no auth and CORS `*`, an EventBridge rule, a legacy Place Index, a KB bucket) plus a `deploy.sh` that updates Lambda code outside the stack.

## Claimed vs real

| Shown in Architecture tab | Real? |
|---|---|
| Amplify hosting | No |
| API Gateway + 2 Lambdas | Yes (but likely failing: data path resolves incorrectly in the Lambda package) |
| Bedrock (Claude) reasoning and emails | No (stub) |
| Bedrock Knowledge Base | No (random pick from JSON) |
| DynamoDB | Tables created and seeded, never read |
| Amazon Location Service | Place Index created, never called |
| EventBridge daily scan | Rule exists (UTC, so it drifts with daylight saving) |
| Pinpoint/SES | No |
| Dynamics CRM | Not shown and not implemented |

## Reused in the new platform

- Opportunity types and rule definitions: Re-up 60–180 days after completion; Cold ≥2 attempts and score ≥50; Cancelled win-back keyed on notes.
- Vertical scoring formula and priority bands (≥80 / ≥60).
- Synthetic datasets: 200 prospects, 150 fundraisers, 36 peer examples, geo data for three areas. These are normalized with a pinned reference date and **without** invented email fallbacks.
- DynamoDB access patterns (by postal code, by status, by prospect).
- UX information architecture and labels.

## Not reused

The single-file UI (XSS-prone `innerHTML`), the handlers, the CloudFormation template, `deploy.sh`, the random generation of fake organizations for unknown ZIP codes, wildcard IAM and open CORS.
