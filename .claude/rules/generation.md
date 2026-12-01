---
paths:
  - "backend/src/fundrive/generation/**"
  - "evals/**"
---

# LLM generation rules

- Prompts are versioned files (`prompts/<agent>/vN/`). Change a prompt by creating a new version, never by editing a released one in place.
- The model receives only a per-request FactSheet plus approved KB snippets, wrapped in clear data delimiters. Never put CRM text in the system prompt.
- Output must be structured (JSON schema) and pass the grounding validator: every number, amount, date, name, email and phone in the output must exist in the FactSheet. Environmental claims must come from the approved list.
- On validation failure: retry once with the validator feedback, then fall back to the deterministic template and flag the result.
- Model ID, prompt version, temperature and max tokens come from configuration, not code.
- Any prompt or validator change must include updated eval datasets and an eval run result in the PR.
