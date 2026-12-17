# Tests for install.ps1 using a throwaway user profile. Run: pwsh -File tests/test_install.ps1
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Installer = Join-Path $Root "install.ps1"
$NSkills = (Get-ChildItem -Path (Join-Path $Root "skills") -Directory).Count

function Invoke-Installer([string]$HomeDir, [string[]]$InstallerArgs) {
    # A fresh pwsh with USERPROFILE/HOME redirected and PATH stripped of assistant CLIs.
    $env:USERPROFILE = $HomeDir; $env:HOME = $HomeDir
    $env:PATH = (Split-Path -Parent (Get-Command pwsh).Source)
    $out = & pwsh -NoProfile -File $Installer @InstallerArgs 2>&1 | Out-String
    return @{ Code = $LASTEXITCODE; Out = $out }
}
function Assert($Cond, [string]$Msg) { if (-not $Cond) { Write-Host "FAIL - $Msg"; exit 1 } else { Write-Host "ok - $Msg" } }

$SavedEnv = @{ USERPROFILE = $env:USERPROFILE; HOME = $env:HOME; PATH = $env:PATH }
$Work = Join-Path ([IO.Path]::GetTempPath()) ("skills-test-" + [guid]::NewGuid())
try {
    $h0 = New-Item -ItemType Directory -Path (Join-Path $Work "h0") -Force
    $r = Invoke-Installer $h0.FullName @()
    Assert ($r.Code -eq 1 -and $r.Out -match "No supported assistant detected") "no tools detected exits 1"

    $h1 = New-Item -ItemType Directory -Path (Join-Path $Work "h1/.codex") -Force
    $h1 = Split-Path -Parent $h1.FullName
    $r = Invoke-Installer $h1 @()
    Assert ($r.Out -match "Detected: OpenAI Codex") "auto-detects Codex from its config dir"
    Assert ((Get-ChildItem (Join-Path $h1 ".codex/skills") -Directory).Count -eq $NSkills) "copies every skill"
    Assert (-not (Test-Path (Join-Path $h1 ".claude"))) "does not create undetected targets"
    Assert (Test-Path (Join-Path $h1 ".codex/skills/presentation-design-suite/assets/fonts/OpenSans/OpenSans-Regular.ttf")) "copies binary assets"

    $h2 = New-Item -ItemType Directory -Path (Join-Path $Work "h2") -Force
    $r = Invoke-Installer $h2.FullName @("-Gemini", "-DryRun")
    Assert ($r.Out -match "\[dry-run\]" -and -not (Test-Path (Join-Path $h2.FullName ".gemini/skills"))) "dry run changes nothing"

    $r = Invoke-Installer $h1 @("-Uninstall")
    Assert ((Get-ChildItem (Join-Path $h1 ".codex/skills")).Count -eq 0) "uninstall removes skills"
    Write-Host "all install.ps1 tests passed"
} finally {
    $env:USERPROFILE = $SavedEnv.USERPROFILE; $env:HOME = $SavedEnv.HOME; $env:PATH = $SavedEnv.PATH
    Remove-Item -Recurse -Force $Work -ErrorAction SilentlyContinue
}
