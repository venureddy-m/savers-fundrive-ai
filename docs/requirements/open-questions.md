# Open questions

Track answers here, with date and source. Do not paste confidential customer material.

## Customer (Savers)

| # | Question | Blocks | Answer |
|---|---|---|---|
| C1 | Exact Dynamics product and version; on-premises or online; auth (AD FS/IFD or Entra ID); network access options | ADR-0007 adapter choice, Phase 6 | |
| C2 | Entities and fields for organizations, contacts and FUNDrive history; metadata export; volumes; ownership/territory model | CRM mapping, RBAC | |
| C3 | Definitions and thresholds for Re-up, Cold, Cancelled, "peer reference"; prioritization rules; scan time and time zone | SO-3 to SO-7 | |
| C4 | Approved messaging, legal guidelines, allowed environmental claims; email policy (CAN-SPAM; CASL if Canada) | SO-8, SO-9 | |
| C5 | Identity provider (Entra ID? Okta?); roles; approximate user count | Auth (Phase 5–6) | |
| C6 | Geography: US only or US + Canada; categories; radius limits | VM-1, VM-7, region choice | |
| C7 | Data retention, classification, residency; security review / pen-test requirements | Security architecture | |
| C8 | UAT acceptance criteria and reviewers | Phase 7 | |

## Internal

| # | Question | Blocks | Answer |
|---|---|---|---|
| I1 | Is the deployed demo identical to the prototype source? Is any other code or configuration not in that repo? | Prototype assessment | |
| I2 | The customer's original requirements diagram; proposal/SOW text for the two agents | Requirements baseline | |
| I3 | Enterprise GitHub org and repository; who is org admin; GitHub plan / security licensing | CI, branch protection | |
| I4 | AWS sandbox account for `dev`; Bedrock model access enabled | Phase 5 | |
| I5 | SOW scope: auto-send? CRM write-back? Canada? environments? who deploys to customer accounts? | Scope | |
| I6 | Source of the "6,500 target FUNDrives / 12K pipeline" figures shown in the demo | UI content | |
| I7 | Must the internal ADLC / AWS AI-DLC process be followed? | Process | |
