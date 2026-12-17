# Install the skills in .\skills into the AI coding assistants found on this machine.
param (
    [switch]$Claude,
    [switch]$Agy,
    [switch]$Gemini,
    [switch]$Codex,
    [switch]$All,
    [switch]$Symlink,
    [switch]$Uninstall,
    [switch]$DryRun,
    [switch]$Help
)

$ErrorActionPreference = "Stop"

if ($Help) {
    @"
Usage: .\install.ps1 [TARGETS] [OPTIONS]

With no target, installs only into the assistants detected on this machine
(by their command on PATH or their config directory).

Targets:
  -Claude      Claude Code          ~\.claude\skills
  -Agy         Google Antigravity   ~\.gemini\config\skills
  -Gemini      Gemini CLI           ~\.gemini\skills
  -Codex       OpenAI Codex         ~\.codex\skills
  -All         All four, even if not detected

Options:
  -Symlink     Link to this repo instead of copying (needs Developer Mode or an elevated shell)
  -Uninstall   Remove these skills from the targets
  -DryRun      Show what would happen without changing anything
  -Help        Show this help
"@ | Write-Host
    exit 0
}

$SourceDir = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "skills"
# Honor USERPROFILE/HOME from the environment (GetFolderPath ignores them); pwsh on Linux/macOS has only HOME.
$HomeDir = if ($env:USERPROFILE) { $env:USERPROFILE } elseif ($env:HOME) { $env:HOME } else { [Environment]::GetFolderPath("UserProfile") }

$Tools = @(
    @{ Id = "claude"; Name = "Claude Code";        Dir = Join-Path $HomeDir ".claude\skills";
       Commands = @("claude");             ConfigDirs = @((Join-Path $HomeDir ".claude")) },
    @{ Id = "agy";    Name = "Google Antigravity"; Dir = Join-Path $HomeDir ".gemini\config\skills";
       Commands = @("agy", "antigravity"); ConfigDirs = @((Join-Path $HomeDir ".gemini\config"), (Join-Path $HomeDir ".gemini\antigravity-cli"),
                                                         (Join-Path $HomeDir ".gemini\antigravity-ide"), (Join-Path $HomeDir ".gemini\antigravity")) },
    @{ Id = "gemini"; Name = "Gemini CLI";         Dir = Join-Path $HomeDir ".gemini\skills";
       Commands = @("gemini");             ConfigDirs = @() },
    @{ Id = "codex";  Name = "OpenAI Codex";       Dir = Join-Path $HomeDir ".codex\skills";
       Commands = @("codex");              ConfigDirs = @((Join-Path $HomeDir ".codex")) }
)

function Test-Detected($Tool) {
    foreach ($c in $Tool.Commands) { if (Get-Command $c -ErrorAction SilentlyContinue) { return $true } }
    foreach ($d in $Tool.ConfigDirs) { if (Test-Path $d -PathType Container) { return $true } }
    return $false
}

function Invoke-Step([string]$Description, [scriptblock]$Action) {
    if ($DryRun) { Write-Host "  [dry-run] $Description" } else { & $Action }
}

$Selected = @()
if ($Claude) { $Selected += "claude" }
if ($Agy)    { $Selected += "agy" }
if ($Gemini) { $Selected += "gemini" }
if ($Codex)  { $Selected += "codex" }

if ($All) {
    $Targets = $Tools
} elseif ($Selected.Count -gt 0) {
    $Targets = $Tools | Where-Object { $Selected -contains $_.Id }
} else {
    $Targets = @($Tools | Where-Object { Test-Detected $_ })
    if ($Targets.Count -eq 0) {
        Write-Host "No supported assistant detected (Claude Code, Antigravity, Gemini CLI, Codex)."
        Write-Host "Pass a target explicitly, e.g. .\install.ps1 -Claude, or -All."
        exit 1
    }
    Write-Host ("Detected: " + (($Targets | ForEach-Object { $_.Name }) -join ", "))
    Write-Host ""
}

$Skills = Get-ChildItem -Path $SourceDir -Directory

foreach ($Tool in $Targets) {
    $TargetDir = $Tool.Dir
    $Count = 0

    if ($Uninstall) {
        Write-Host "Uninstalling from $($Tool.Name) ($TargetDir)"
        foreach ($Skill in $Skills) {
            $Dest = Join-Path $TargetDir $Skill.Name
            if (Test-Path $Dest) {
                Invoke-Step "remove $Dest" { Remove-Item -Path $Dest -Recurse -Force }
                $Count++
            }
        }
        Write-Host "Removed $Count skills.`n"
        continue
    }

    $Verb = if ($Symlink) { "Linking" } else { "Installing" }
    Write-Host "$Verb skills for $($Tool.Name) -> $TargetDir"
    if (-not (Test-Path $TargetDir)) {
        Invoke-Step "create $TargetDir" { New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null }
    }

    foreach ($Skill in $Skills) {
        $Dest = Join-Path $TargetDir $Skill.Name
        if (Test-Path $Dest) {
            Invoke-Step "remove $Dest" { Remove-Item -Path $Dest -Recurse -Force }
        }
        if ($Symlink) {
            Invoke-Step "link $Dest -> $($Skill.FullName)" {
                try {
                    New-Item -ItemType SymbolicLink -Path $Dest -Target $Skill.FullName | Out-Null
                } catch {
                    Write-Warning "Symlink failed ($($_.Exception.Message)); copying instead. Enable Developer Mode or run elevated to link."
                    Copy-Item -Path $Skill.FullName -Destination $Dest -Recurse -Force
                }
            }
        } else {
            Invoke-Step "copy $($Skill.FullName) -> $Dest" { Copy-Item -Path $Skill.FullName -Destination $Dest -Recurse -Force }
        }
        $Count++
    }

    # Remove dangling symlinks left behind by skills deleted from this repo.
    if (Test-Path $TargetDir) {
        Get-ChildItem -Path $TargetDir -Force | Where-Object { $_.LinkType -eq "SymbolicLink" } | ForEach-Object {
            $LinkTarget = @($_.Target)[0]
            if ($LinkTarget -and $LinkTarget.StartsWith($SourceDir) -and -not (Test-Path $LinkTarget)) {
                $Stale = $_.FullName
                Invoke-Step "prune $Stale" { Remove-Item -Path $Stale -Force }
                Write-Host "  pruned stale link: $($_.Name)"
            }
        }
    }
    Write-Host "Configured $Count skills.`n"
}

Write-Host "Done."
