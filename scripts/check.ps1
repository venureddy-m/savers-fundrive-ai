#Requires -Version 7.0
<#
.SYNOPSIS
    Runs the same quality gates as CI: format, lint, types, tests, contract lint.
.PARAMETER Scope
    all (default), backend, or web.
#>
[CmdletBinding()]
param(
    [ValidateSet('all', 'backend', 'web')]
    [string]$Scope = 'all'
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$failures = [System.Collections.Generic.List[string]]::new()

function Invoke-Step([string]$Name, [scriptblock]$Command) {
    Write-Host "==> $Name" -ForegroundColor Cyan
    & $Command
    if ($LASTEXITCODE -ne 0) { $failures.Add($Name) }
}

if ($Scope -in 'all', 'backend') {
    $backend = Join-Path $repoRoot 'backend'
    Invoke-Step 'backend: ruff format --check' { uv run --directory $backend ruff format --check . }
    Invoke-Step 'backend: ruff check' { uv run --directory $backend ruff check . }
    Invoke-Step 'backend: mypy --strict' { uv run --directory $backend mypy }
    Invoke-Step 'backend: pytest (not live)' { uv run --directory $backend pytest -m 'not live' --cov=fundrive --cov-report=term-missing }
}

if ($Scope -in 'all', 'web') {
    if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
        Write-Warning 'Node.js not found - skipping web and contract checks. Run ./scripts/bootstrap.ps1 after installing Node.'
    }
    else {
        Push-Location $repoRoot
        try {
            Invoke-Step 'contract: spectral lint' { pnpm run lint:contract }
            Invoke-Step 'web: prettier --check' { pnpm run format:check }
            Invoke-Step 'web: typecheck + lint + test' { pnpm --filter web check }
        }
        finally { Pop-Location }
    }
}

if ($failures.Count -gt 0) {
    Write-Host "FAILED: $($failures -join ', ')" -ForegroundColor Red
    exit 1
}
Write-Host 'All checks passed.' -ForegroundColor Green
