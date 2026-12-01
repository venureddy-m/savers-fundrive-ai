---
paths:
  - "apps/web/**"
---

# Frontend rules (React + TypeScript)

- API types come only from `src/api/schema.d.ts`, generated from the OpenAPI contract. Never hand-write API shapes.
- All server state goes through TanStack Query; do not cache it in component state.
- Render untrusted content (CRM, Places, LLM drafts) as **text**. `dangerouslySetInnerHTML` and `innerHTML` are banned by lint.
- Accessibility target is WCAG 2.2 AA: semantic elements, labelled controls, keyboard operable, visible focus. `jsx-a11y` must pass.
- Label AI-generated drafts in the UI: "AI-generated, review before sending".
- No environment-specific URLs in code. The API is same-origin at `/api`.
- Tests: Vitest + Testing Library. Query by role or text, not by CSS class.
