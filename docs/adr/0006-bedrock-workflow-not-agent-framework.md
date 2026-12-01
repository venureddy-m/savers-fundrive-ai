# ADR-0006: Deterministic workflows with Bedrock Converse, not an autonomous agent framework

- **Status:** Accepted
- **Date:** 2026-12-01

## Context

Both "agents" follow fixed sequences: retrieve CRM or Places data → apply rules (eligibility, scoring, matching) → generate prose (email or call script). Eligibility, prioritization and access control must be deterministic and auditable. Generated content must never invent history, amounts, contacts or environmental claims.

## Decision

- Implement each agent as a code-orchestrated pipeline.
- Call Amazon Bedrock **Converse** only for text generation, with:
  - a per-request FactSheet and approved Knowledge Base snippets as delimited data;
  - structured (JSON schema) output;
  - a deterministic grounding validator, with one retry and then a template fallback;
  - Bedrock Guardrails as defense in depth.
- The model has **no tools** and triggers no side effects.
- Model ID, inference profile, prompt version and parameters are configuration.

## Alternatives considered

| Option | Pros | Cons |
|---|---|---|
| Bedrock Agents / AgentCore / Strands (AWS) | Tool-use autonomy, managed runtime | Non-deterministic control flow for logic that must be deterministic; harder to test and audit; more cost |
| LangChain / LangGraph | Ecosystem | Third-party, extra abstraction, against ADR-0008 |

## Consequences

Testable, auditable and cheaper. If open-ended conversational features are added later, adopt Strands Agents or Bedrock AgentCore (AWS) and record it in a new ADR.
