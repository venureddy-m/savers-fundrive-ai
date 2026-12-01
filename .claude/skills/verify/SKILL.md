---
name: verify
description: Run the right quality gates for what changed (format, lint, types, tests, contract) and report actual results. Use before declaring any change complete.
---

# Verify a change

1. Find what changed: `git status --short` and `git diff --stat`.
2. Pick the scope:
   - Only `backend/**` changed: `./scripts/check.ps1 -Scope backend`
   - Only `apps/web/**` changed: `./scripts/check.ps1 -Scope web`
   - `contracts/**` or anything else changed: `./scripts/check.ps1` (all)
3. If `contracts/openapi/**` changed, also confirm the backend contract tests and the web typecheck passed, because they consume the contract.
4. Report the **actual** outcome: commands run, pass or fail, and the failing output if any.
5. If something fails, fix the cause. Never weaken a rule, skip a test or add an unexplained `ignore`.
