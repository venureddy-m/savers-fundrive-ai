---
name: write-tests
description: Add meaningful tests for existing code (unit, contract, component) using deterministic synthetic fixtures. Use when asked to improve test coverage or test a module.
---

# Write tests

1. **Read the code and its contract or requirement.** Test behaviour, not implementation details.
2. **Choose the level:**
   - Domain rules → pure pytest unit tests. Use hypothesis for scoring and threshold properties.
   - Use cases → tests with in-memory or fake adapters.
   - API → contract tests against `contracts/openapi`.
   - Web → Vitest + Testing Library, querying by role or text.
3. **Cover** the happy path, boundaries (thresholds, empty, missing CRM data vs confirmed absence), error paths, and untrusted input (injection-like strings rendered as text).
4. **Fixtures:** synthetic and deterministic only. Pin dates via the `Clock` port. Never use real customer data.
5. **No live calls** in default tests. Mark anything needing AWS or the CRM `@pytest.mark.live`.
6. **Verify** with the `verify` skill and report the results. Treat coverage as a signal, not the goal.
