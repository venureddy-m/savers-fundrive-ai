# Local development guide (Windows / PowerShell / VS Code)

Local development needs **no AWS account and no customer credentials**. All integrations use synthetic or fake adapters.

## 1. Prerequisites (one time)

```powershell
winget install --id Microsoft.PowerShell -e     # PowerShell 7+
winget install --id Git.Git -e
winget install --id astral-sh.uv -e             # Python toolchain manager
winget install --id OpenJS.NodeJS.LTS -e        # Node.js 22 LTS (repo pins 22 in .node-version)
winget install --id Microsoft.VisualStudioCode -e
```

Python itself is installed by `uv` (3.13, pinned in `backend/.python-version`). pnpm is provided by Corepack, pinned in the root `package.json`.

The AWS CLI is only needed from Phase 5: `winget install --id Amazon.AWSCLI -e`.

## 2. Setup

```powershell
git clone <repo-url>
cd savers-fundrive-ai
./scripts/bootstrap.ps1
uvx pre-commit install          # optional but recommended: gitleaks + ruff on commit
```

## 3. Run

```powershell
./scripts/dev.ps1               # API http://127.0.0.1:8000, web http://localhost:5173
./scripts/dev.ps1 -ApiOnly      # backend only
```

The web dev server proxies `/api/*` to the local API, the same same-origin layout CloudFront provides when deployed.

### Local identity

The local server adds a fake signed-in user, `dev.rep@example.test` with role `fundrive-rep`. To impersonate someone else, send headers:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/v1/health -Headers @{ 'X-Dev-User' = 'manager@example.test'; 'X-Dev-Roles' = 'fundrive-manager' }
```

This exists only in `backend/devtools/`. That code is never packaged, refuses to start unless `FUNDRIVE_ENV=local`, and deployed APIs sit behind the API Gateway JWT authorizer.

## 4. Test and check

```powershell
./scripts/check.ps1                                  # everything CI runs
./scripts/check.ps1 -Scope backend
uv run --directory backend pytest -k health -v       # filtered
pnpm --filter web test:watch                         # web tests in watch mode
```

## 5. Debugging (VS Code)

Use the `.vscode/launch.json` configurations:
- **Backend: local API server.** Set breakpoints anywhere in `backend/src`.
- **Backend: pytest current file**.
- **Web: Chrome against Vite** (start `./scripts/dev.ps1` first).

## 6. Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `FUNDRIVE_ENV` | `local` | `local`, `dev`, `test`, `uat` or `prod`. Deployed stacks never use `local` |
| `FUNDRIVE_LOG_LEVEL` | `INFO` | Backend log level |
| `FUNDRIVE_APP_VERSION` | `0.1.0` | Reported by `/v1/health` |

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| `uv` or `node` not found | Reopen the terminal after `winget install` so PATH refreshes |
| Port 8000 or 5173 in use | `./scripts/dev.ps1 -ApiPort 8001` (also update the Vite proxy) or stop the other process |
| Scripts blocked by execution policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `schema.d.ts` missing | `pnpm --filter web generate:api` (it also runs automatically in `dev`, `typecheck` and `build`) |
