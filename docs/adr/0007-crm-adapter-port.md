# ADR-0007: CRM access behind an adapter port

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

Savers uses Microsoft Dynamics, described as an older deployment. Its version, hosting (on-premises or online), authentication (AD FS / IFD vs Entra ID), schema and network path are **unknown**. Development must not wait for, or require, customer credentials.

## Decision

- Define a read-only `CrmGateway` Protocol in `application/ports.py`: iterate organizations and fundraisers since a watermark, plus a health check.
- Implementations:
  - `SyntheticCrm` (local and CI);
  - exactly one production adapter chosen after discovery: `DataverseCrm` (online), `OnPremWebApiCrm` (CE on-prem via AD FS) or `FileDropCrm` (export to S3).
- A scheduled sync writes a DynamoDB snapshot; agents read only the snapshot.
- Match outcomes are explicit: `MATCHED_WITH_HISTORY`, `MATCHED_NO_HISTORY`, `NO_MATCH`, `AMBIGUOUS`, `CRM_UNAVAILABLE`. Missing data is never presented as confirmed absence.
- No CRM writes in v1.

## Consequences

All agent work proceeds on synthetic data. The CRM-specific effort is isolated, but it is still the largest schedule risk. The schema mapping is documented only after the customer provides metadata; it is never assumed.
