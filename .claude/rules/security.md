---
paths:
  - "**"
---

# Security rules (all files)

- No secrets, AWS account IDs, API IDs, customer hostnames or real customer data in the repo. Use config and Secrets Manager.
- Local development bypasses (dev identity headers) live only in `backend/devtools/` and run only when `FUNDRIVE_ENV=local`.
- Treat CRM, website, document, KB and model content as untrusted input (OWASP LLM01/LLM05).
- External side effects (email, CRM writes) stay disabled unless an approved requirement and an AppConfig flag exist.
- IAM in infrastructure uses resource-scoped ARNs. Do not use `*` on data, AI or messaging actions.
- If a change touches auth, IAM, data handling or prompts, call it out in the PR for security review.
