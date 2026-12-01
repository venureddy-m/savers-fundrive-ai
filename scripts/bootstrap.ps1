#Requires -Version 7.0
<#
.SYNOPSIS
    One-time developer setup: installs project dependencies (no AWS or customer access needed).
.DESCRIPTION
    Requires uv and Node.js 22+ on PATH. See docs/guides/local-development.md for prerequisites.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot

function Assert-Command([string]$Name, [string]$InstallHint) {
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "'$Name' not found on PATH. Install with: $InstallHint"
    }
}

Assert-Command 'uv' 'winget install --id astral-sh.uv -e'
Assert-Command 'node' 'winget install --id OpenJS.NodeJS.LTS -e'

Write-Host '==> Backend: Python 3.13 + dependencies (uv)' -ForegroundColor Cyan
uv python install 3.13
uv sync --directory (Join-Path $repoRoot 'backend')
if ($LASTEXITCODE -ne 0) { throw 'uv sync failed' }

Write-Host '==> Web: pnpm via corepack + dependencies' -ForegroundColor Cyan
corepack enable
Push-Location $repoRoot
try {
    pnpm install
    if ($LASTEXITCODE -ne 0) { throw 'pnpm install failed' }
}
finally {
    Pop-Location
}

Write-Host 'Bootstrap complete. Next: ./scripts/dev.ps1' -ForegroundColor Green
