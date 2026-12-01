# Security policy

## Reporting a vulnerability

Do **not** open a public issue. Use GitHub private vulnerability reporting (Security → Advisories → Report a vulnerability) or contact the repository owners directly. Include the affected component, the impact, reproduction steps and the correlation ID if one is available. Never include customer data or credentials.

## Baseline controls

- No secrets in the repository. Runtime secrets live in AWS Secrets Manager, and secret scanning (gitleaks) runs in pre-commit and CI.
- Dependencies are pinned and audited in CI (pip-audit, pnpm audit). Code is scanned by Amazon Inspector Code Security once connected (see ADR-0008).
- Local-only developer conveniences (`backend/devtools/`) are never packaged and refuse to run outside `FUNDRIVE_ENV=local`.
- External side effects (email sending, CRM writes) are disabled by default.
- CRM, Places, knowledge base and model output are treated as untrusted data.

These controls are aligned with OWASP and NIST SSDF practices. They are **not** a claim of formal compliance or certification.
