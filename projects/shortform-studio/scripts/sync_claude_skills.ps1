<#
.SYNOPSIS
    Mirrors all Antigravity skills (.agents/skills and series/*/.agents/skills)
    into .claude/skills/ so the same skills work in Claude Code too.

.EXAMPLE
    .\scripts\sync_claude_skills.ps1
#>

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$TargetRoot = Join-Path $RepoRoot ".claude\skills"

if (-not (Test-Path $TargetRoot)) {
    New-Item -ItemType Directory -Path $TargetRoot -Force | Out-Null
}

$SourceRoots = @()
$RootSkills = Join-Path $RepoRoot ".agents\skills"
if (Test-Path $RootSkills) {
    $SourceRoots += $RootSkills
}

$SeriesDir = Join-Path $RepoRoot "series"
if (Test-Path $SeriesDir) {
    Get-ChildItem -Path $SeriesDir -Directory | Where-Object { -not $_.Name.StartsWith("_") } | ForEach-Object {
        $Candidate = Join-Path $_.FullName ".agents\skills"
        if (Test-Path $Candidate) {
            $SourceRoots += $Candidate
        }
    }
}

$Count = 0
foreach ($SrcRoot in $SourceRoots) {
    Get-ChildItem -Path $SrcRoot -Directory | ForEach-Object {
        $SkillFile = Join-Path $_.FullName "SKILL.md"
        if (Test-Path $SkillFile) {
            $Dest = Join-Path $TargetRoot $_.Name
            if (Test-Path $Dest) {
                Remove-Item -Path $Dest -Recurse -Force
            }
            Copy-Item -Path $_.FullName -Destination $Dest -Recurse -Force
            Write-Output "Synced: $($_.Name)"
            $Count++
        }
    }
}

Write-Output "Done. Synced $Count skills into $TargetRoot"
