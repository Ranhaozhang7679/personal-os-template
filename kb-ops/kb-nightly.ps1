# Nightly knowledge-base exploration via claude CLI (headless)
# Triggered by Task Scheduler (or manual run).
# Log: <kb-ops>/logs/nightly-run-<stamp>.log
# NOTE: keep this script pure-ASCII; CJK lives only in the prompt file
#       (read with -Encoding UTF8) and inside the vault (handled by claude/Node).
#
# Usage:
#   .\kb-nightly.ps1
#   .\kb-nightly.ps1 -VaultRoot 'D:\myvault' -ClaudeExe 'C:\path\to\claude.exe'
#
# Environment variables (defaults):
#   VAULT_ROOT   vault root directory (required: set in env or pass -VaultRoot)
#   CLAUDE_EXE   claude executable path (optional; auto-detected via Get-Command)
#
# Required env for the prompt's child scripts (kb_ocr_media.py etc.):
#   SILICONFLOW_API_KEY  for OCR (kb_ocr_media.py)
param(
    [string]$VaultRoot = $env:VAULT_ROOT,
    [string]$ClaudeExe = $env:CLAUDE_EXE
)

$ErrorActionPreference = 'Continue'
# Force UTF-8 on every pipe to/from native exe (PS 5.1 default is ASCII -> mangles CJK)
$OutputEncoding = [System.Text.UTF8Encoding]::new()
[Console]::InputEncoding  = [System.Text.UTF8Encoding]::new()
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()

if (-not $VaultRoot) {
    Write-Error "VAULT_ROOT not set. Pass -VaultRoot <path> or set `$env:VAULT_ROOT."
    exit 2
}
Set-Location $VaultRoot

# --- locate claude.exe ---
if (-not $ClaudeExe) {
    $cmd = Get-Command claude -ErrorAction SilentlyContinue
    if ($cmd) { $ClaudeExe = $cmd.Source }
}
if (-not $ClaudeExe -or -not (Test-Path $ClaudeExe)) {
    Write-Error "claude.exe not found. Set `$env:CLAUDE_EXE or pass -ClaudeExe <path>."
    exit 2
}

# --- tunables ---
$timeoutMin = 90                       # hard cap in minutes. The claude loop stops on its own
                                      # (page budget reached, or nothing left to deepen); this only
                                      # fires if it runs away (stuck note / infinite loop).

$scriptDir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$promptFile = Join-Path $scriptDir 'kb-nightly-prompt.md'
$logDir     = Join-Path $scriptDir 'logs'

$stamp  = Get-Date -Format 'yyyy-MM-dd_HHmm'
$outLog = Join-Path $logDir "nightly-run-$stamp.log"
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir | Out-Null }

# Run claude headless: feed the prompt file via stdin (-RedirectStandardInput),
# capture stdout/stderr to temp files, enforce a hard timeout via WaitForExit + Kill.
# NOTE: PS 5.1 Tee-Object has NO -Encoding param (PS 6+ only) -> would abort the pipeline.
# Start-Process writes native output verbatim to the temp files (claude emits UTF-8 bytes),
# which we read back with -Encoding UTF8. Kill() terminates claude.exe itself; a stray child
# node process (rare) would need a manual kill, noted in the TIMEOUT banner below.
$tmpOut   = [System.IO.Path]::GetTempFileName()
$tmpErr   = [System.IO.Path]::GetTempFileName()
$timedOut = $false
try {
    $proc = Start-Process -FilePath $ClaudeExe `
        -ArgumentList '-p','--output-format','text' `
        -RedirectStandardInput  $promptFile `
        -RedirectStandardOutput $tmpOut `
        -RedirectStandardError  $tmpErr `
        -NoNewWindow -PassThru
    if (-not $proc.WaitForExit($timeoutMin * 60)) {
        try { $proc.Kill() } catch { }
        $timedOut = $true
    }
    $result  = Get-Content -Raw -Encoding UTF8 $tmpOut
    $errText = Get-Content -Raw -Encoding UTF8 $tmpErr
} finally {
    Remove-Item $tmpOut, $tmpErr -Force -ErrorAction SilentlyContinue
}

if ($timedOut) {
    $banner = "TIMEOUT: pipeline exceeded ${timeoutMin}min hard cap, claude was force-stopped. " +
              "Deepened notes are atomic writes, so whatever finished is saved; check the nightly " +
              "exploration log for what completed. If a stray claude.exe still runs, kill it manually."
    $result = if ($result) { $banner + "`n`n--- partial stdout ---`n" + $result } else { $banner }
}
if ($errText) { $result = ($result + "`n`n--- stderr ---`n" + $errText) }

$result | Out-File -FilePath $outLog -Encoding UTF8
$result
