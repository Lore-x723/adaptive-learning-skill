param([switch]$Real, [int]$Port=3000)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$python = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $python) { throw "Install Python 3.10+ and enable Add Python to PATH." }
& $python scripts/doctor.py
if ($LASTEXITCODE -ne 0) { throw "Environment check failed" }
$base = if ($env:ALS_DB) { $env:ALS_DB } else { Join-Path $HOME '.als/learning.sqlite3' }
if (-not $Real) {
    $base = Join-Path $HOME '.als/demo-v02.sqlite3'
    & $python scripts/als.py --db $base demo
    if ($LASTEXITCODE -ne 0) { throw "Demo initialization failed" }
}
Write-Host "Database: $base"
Write-Host "Open http://127.0.0.1:$Port (Ctrl+C to stop)"
& $python dashboard/server.py --db $base --port $Port
if ($LASTEXITCODE -ne 0) { throw "Dashboard failed; check whether the port is occupied." }
