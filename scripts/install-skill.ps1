param([Parameter(Mandatory=$true)][string]$ProjectPath)
$ErrorActionPreference = "Stop"
$source = Split-Path -Parent $PSScriptRoot
$dest = Join-Path $ProjectPath '.agents/skills/adaptive-learning-skill'
if (Test-Path $dest) { throw "Destination exists. Back it up and remove it explicitly before upgrading: $dest" }
New-Item -ItemType Directory -Force -Path $dest | Out-Null
foreach ($name in @('SKILL.md','LICENSE','agents','scripts','references','examples','dashboard','docs','requirements.txt')) {
    Copy-Item -Recurse -Path (Join-Path $source $name) -Destination $dest
}
Write-Host "Installed to $dest. Open Codex in $ProjectPath; check /skills and invoke `$adaptive-learning-skill."
