<#
.SYNOPSIS
    Installs the global Antigravity AI orchestration setup on Windows.
.DESCRIPTION
    Copies agents, skills, plugins, and the sanitized MCP config template
    from this repository into $env:USERPROFILE\.gemini\config\ and
    $env:USERPROFILE\.agents\. Never overwrites an existing mcp_config.json.
.PARAMETER Force
    Overwrite existing agent, skill, and plugin folders.
#>
[CmdletBinding()]
param(
    [switch]$Force
)

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$GeminiDst = Join-Path $env:USERPROFILE ".gemini\config"
$AgentsDst = Join-Path $env:USERPROFILE ".agents"

function Copy-FolderSafe {
    param(
        [string]$Source,
        [string]$Destination,
        [string]$Label
    )
    if (-not (Test-Path $Source)) {
        Write-Warning "Missing source folder: $Source"
        return
    }
    New-Item -ItemType Directory -Force -Path $Destination | Out-Null
    Get-ChildItem -Path $Source -Directory | ForEach-Object {
        $target = Join-Path $Destination $_.Name
        if ((Test-Path $target) -and -not $Force) {
            Write-Host "  [SKIP] $Label/$($_.Name) already exists (pass -Force to overwrite)." -ForegroundColor Yellow
        } else {
            Copy-Item -Path $_.FullName -Destination $target -Recurse -Force
            Write-Host "  [OK]   Installed $Label/$($_.Name)" -ForegroundColor Green
        }
    }
}

Write-Host "=== Installing AI Orchestration Kit ===" -ForegroundColor Cyan
Write-Host "Source: $RepoRoot"
Write-Host "Target: $GeminiDst and $AgentsDst`n"

# 1. Sub-agents
Copy-FolderSafe -Source (Join-Path $RepoRoot "global-config\gemini\agents") `
    -Destination (Join-Path $GeminiDst "agents") -Label "agents"

# 2. Gemini skills
Copy-FolderSafe -Source (Join-Path $RepoRoot "global-config\gemini\skills") `
    -Destination (Join-Path $GeminiDst "skills") -Label "gemini/skills"

# 3. Gemini plugins
Copy-FolderSafe -Source (Join-Path $RepoRoot "global-config\gemini\plugins") `
    -Destination (Join-Path $GeminiDst "plugins") -Label "plugins"

# 4. Shared ~/.agents skills + lockfile
Copy-FolderSafe -Source (Join-Path $RepoRoot "global-config\agents-shared\skills") `
    -Destination (Join-Path $AgentsDst "skills") -Label ".agents/skills"

$lockSrc = Join-Path $RepoRoot "global-config\agents-shared\.skill-lock.json"
$lockDst = Join-Path $AgentsDst ".skill-lock.json"
if ((Test-Path $lockSrc) -and (-not (Test-Path $lockDst) -or $Force)) {
    Copy-Item -Path $lockSrc -Destination $lockDst -Force
    Write-Host "  [OK]   Installed .agents/.skill-lock.json" -ForegroundColor Green
}

# 5. Sanitized MCP config template (NEVER clobber existing user keys!)
$mcpExample = Join-Path $RepoRoot "global-config\gemini\mcp_config.example.json"
$mcpLive = Join-Path $GeminiDst "mcp_config.json"
if (Test-Path $mcpLive) {
    Write-Host "`n  [KEEP] Existing $mcpLive left untouched so your keys stay safe." -ForegroundColor Yellow
    Write-Host "         Compare manually with $mcpExample to add new servers."
} else {
    Copy-Item -Path $mcpExample -Destination $mcpLive -Force
    Write-Host "`n  [OK]   Created $mcpLive from template." -ForegroundColor Green
    Write-Host "         Open it and fill in ONLY the MCP servers/API keys you plan to use."
}

Write-Host "`nDone! Restart Antigravity (or refresh MCP Servers) to load everything." -ForegroundColor Cyan
Write-Host "Next: follow SETUP_NEW_MACHINE.md to verify your crew and optionally set up shortform-studio."
