# Functional requirements (v0.1, draft)

Status tags:
- **C** Confirmed in the engagement discussion
- **P** Prototype behaviour (needs customer confirmation)
- **R** Recommendation
- **A** Assumption

Sources: the 2026-11-24 kickoff discussion, the demo prototype and the public FUNDrive site. There is no written customer requirements document yet; see [open-questions.md](open-questions.md).

## Users and roles

| ID | Requirement | Status |
|---|---|---|
| USR-1 | Users are Savers sales and contact-center reps covering multiple regions | C |
| USR-2 | Roles: `fundrive-rep`, `fundrive-manager`, `fundrive-admin` | R |
| USR-3 | Sign-in uses the Savers corporate IdP (via Cognito federation) | R/A |

## Strategic Outreach Agent (SO)

| ID | Requirement | Status |
|---|---|---|
| SO-1 | Read prospects and FUNDrive history from Microsoft Dynamics CRM | C |
| SO-2 | Run on a schedule (daily, early morning) | C |
| SO-3 | Classify opportunities as Re-up, Cold or Cancelled win-back | C (types) / P (rules) |
| SO-4 | Re-up rule: completed drive ended 60–180 days ago | P |
| SO-5 | Cold rule: ≥2 contact attempts and lead score ≥50, not interested/new | P |
| SO-6 | Cancelled: every cancelled drive, with a win-back score from notes | P |
| SO-7 | Prioritize and explain each recommendation (reasons shown to rep) | C |
| SO-8 | Generate a personalized email draft grounded in approved knowledge and legal guidelines | C |
| SO-9 | Drafts never invent history, amounts, contacts or environmental claims | R (mandatory) |
| SO-10 | Automatic email sending | **Not in scope unless approved**; disabled by default |

## Vertical Marketing Agent (VM)

| ID | Requirement | Status |
|---|---|---|
| VM-1 | Input: ZIP/postal code, radius, organization category | C |
| VM-2 | Discover nearby organizations via Amazon Location Service | C |
| VM-3 | Cross-reference with CRM; show prior FUNDrive / peer reference / no response | C |
| VM-4 | Distinguish "not found in CRM" from "confirmed no history" | R (mandatory) |
| VM-5 | Score and rank prospects (prototype formula: base 40, type, sub-groups, proximity, CRM status) | C (scoring) / P (formula) |
| VM-6 | Generate a call script per prospect | C |
| VM-7 | Radius options 5 / 10 / 25 / 50 miles; categories School, Sports, Church, Scouts, Community | P |
| VM-8 | Never fabricate organizations for unknown areas (prototype did) | R (mandatory) |

## Out of scope (initial delivery)

- Automated outbound calling or SMS (e.g. Amazon Connect).
- Automatic email delivery.
- CRM write-back.

Each of these needs explicit SOW approval.
