#Requires -Version 5.1
<#
.SYNOPSIS
    Installs custom Claude Code skills to the personal skills directory.
.DESCRIPTION
    Copies all skill subdirectories from skills/ into ~/.claude/skills/.
    Safe to re-run — existing skills are overwritten with the latest version.
#>

$skillsSource = Join-Path $PSScriptRoot "skills"
$skillsDest   = Join-Path $HOME ".claude\skills"

if (-not (Test-Path $skillsDest)) {
    New-Item -ItemType Directory -Path $skillsDest -Force | Out-Null
    Write-Host "Created $skillsDest"
}

$dirs = Get-ChildItem -Path $skillsSource -Directory

if ($dirs.Count -eq 0) {
    Write-Host "No skill directories found in $skillsSource"
    exit 0
}

foreach ($dir in $dirs) {
    $dest = Join-Path $skillsDest $dir.Name
    Copy-Item -Path $dir.FullName -Destination $dest -Recurse -Force
    Write-Host "Installed: $($dir.Name)"
}

Write-Host "`nDone. $($dirs.Count) skill(s) installed to $skillsDest"
