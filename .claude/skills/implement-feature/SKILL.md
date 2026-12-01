---
name: implement-feature
description: Implement a feature or requirement end-to-end following the repo's contract-first, layered architecture. Use when asked to build new functionality.
---

# Implement a feature

1. **Understand.** Read the requirement (`docs/requirements/`), related ADRs, the OpenAPI contract and existing code in the affected layers. Note whether the requirement is Confirmed, Prototype, Recommendation or Assumption.
2. **Plan.** List the files to change per layer and the tests to add. Call out assumptions and any new dependency, with a justification.
3. **Contract first.** If the API changes, update `contracts/openapi/fundrive-api.v1.yaml` (additive only) before writing handlers.
4. **Inside out.** Build in this order:
   1. `domain` (pure logic + unit tests)
   2. `application` (use case + port changes + tests with fake adapters)
   3. `adapters`
   4. `entrypoints`
   5. web feature (component tests)
5. **No side effects, no fabrication.** Follow the rules in `CLAUDE.md`.
6. **Verify.** Run the `verify` skill and fix any failures properly.
7. **Docs.** Update traceability (`docs/requirements/traceability.md`), guides and ADRs if needed.
8. **Report** what changed, the validation results, assumptions and open questions.
