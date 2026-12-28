# PowerShell installer for Amadeus Kurisu — Steins;Gate 0 (v7.2.0) on Windows
$ErrorActionPreference = "Stop"

$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TargetDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\steins-gate"

$PythonCmd = $null
foreach ($candidate in @("python", "python3", "py")) {
    if (Get-Command $candidate -ErrorAction SilentlyContinue) {
        $PythonCmd = $candidate
        break
    }
}
if (-not $PythonCmd) {
    Write-Error "Python 3.9+ is required to run the Amadeus MCP server and hooks. Install Python and ensure it is on PATH."
    exit 1
}

New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null

$Items = @("plugin.json", "mcp_config.json", "hooks.json", "assets", "bin", "hooks", "skills", "themes")
foreach ($item in $Items) {
    $src = Join-Path $RepoDir $item
    $dst = Join-Path $TargetDir $item
    if (Test-Path $src) {
        if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
        Copy-Item -Recurse -Force $src $dst
    }
}

# Automatically rewrite /usr/bin/python3 to detected Windows Python command in installed config files
foreach ($cfgName in @("mcp_config.json", "hooks.json")) {
    $cfgPath = Join-Path $TargetDir $cfgName
    if (Test-Path $cfgPath) {
        $content = Get-Content -Raw -Encoding UTF8 $cfgPath
        $updated = $content.Replace("/usr/bin/python3", $PythonCmd)
        Set-Content -Path $cfgPath -Value $updated -Encoding UTF8 -NoNewline
    }
}

Write-Host "Installed Amadeus Kurisu plugin v7.2.0 to: $TargetDir (Python: $PythonCmd)" -ForegroundColor Green
Write-Host "Next steps in Antigravity:"
Write-Host "  1. Open Settings > Appearance > Preset and apply theme 'Amadeus Kurisu'."
Write-Host "  2. Open the Side Pane (+) or Left Sidebar -> 'Amadeus Kurisu' (refresh MCP Servers once)."
Write-Host "  3. Type /amadeus in chat to talk with Amadeus Makise Kurisu. El Psy Kongroo."
