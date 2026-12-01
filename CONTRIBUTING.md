# Contributing

## Workflow

1. Create a short-lived branch from `main`: `feat/<topic>`, `fix/<topic>`, `docs/<topic>`, `chore/<topic>`.
2. Make a focused change. If the API changes, update the OpenAPI contract first.
3. Run `./scripts/check.ps1` locally. CI runs the same gates.
4. Open a PR using the template. PR titles follow [Conventional Commits](https://www.conventionalcommits.org/), for example `feat(outreach): add cancelled win-back rule`.
5. Get CODEOWNERS approval: 1 reviewer, or 2 for `infra/`, `generation/` prompts and `.github/`. All required checks must be green. Squash-merge.

## Commit messages

Use Conventional Commits: `type(scope): summary`, where type is one of `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `ci` or `chore`. Breaking changes use `!` and a `BREAKING CHANGE:` footer. Inside `/v1`, breaking API changes are not allowed.

## Versioning and releases

The project follows Semantic Versioning, with release tags `vX.Y.Z` and [CHANGELOG.md](CHANGELOG.md). Release automation is added with the deployment pipeline (Phase 5).

## AI-assisted contributions

AI-generated code goes through the same review, CI and security gates as human code. Follow [CLAUDE.md](CLAUDE.md).

## Dependencies

Add a dependency only with a justification in the PR. Versions are pinned through `backend/uv.lock` and `pnpm-lock.yaml`, and both lockfiles are committed. Dependabot proposes weekly updates.
