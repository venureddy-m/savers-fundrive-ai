#Requires -Version 7.0
<#
.SYNOPSIS
    Runs the app locally: Python API on :8000 and Vite web app on :5173 (proxying /api).
.DESCRIPTION
    Uses synthetic data and local adapters only. FUNDRIVE_ENV is forced to 'local'.
    Press Ctrl+C to stop both processes.
#>
[CmdletBinding()]
param(
    [int]$ApiPort = 8000,
    [switch]$ApiOnly
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$env:FUNDRIVE_ENV = 'local'

$api = Start-Process -FilePath 'uv' -NoNewWindow -PassThru -ArgumentList @(
    'run', '--directory', (Join-Path $repoRoot 'backend'),
    'python', '-m', 'devtools.local_server', '--port', $ApiPort
)
Write-Host "API started (pid $($api.Id)) on http://127.0.0.1:$ApiPort" -ForegroundColor Cyan

try {
    if ($ApiOnly) {
        Wait-Process -Id $api.Id
    }
    else {
        Push-Location $repoRoot
        try { pnpm --filter web dev } finally { Pop-Location }
    }
}
finally {
    if (-not $api.HasExited) { Stop-Process -Id $api.Id -Force }
}
