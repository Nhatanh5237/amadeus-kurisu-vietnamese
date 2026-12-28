# PowerShell installer for Amadeus Kurisu — Steins;Gate 0 (v7.0.0) on Windows
$ErrorActionPreference = "Stop"

$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TargetDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\steins-gate"

$PythonCmd = $null
foreach ($candidate in @("py", "python", "python3")) {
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

# Stop any running local TTS daemon holding a lock on tts_service/ before updating files
$TtsPidFile = Join-Path $env:USERPROFILE ".gemini\antigravity\plugin_data\steins-gate\amadeus_tts.pid"
if (Test-Path $TtsPidFile) {
    $oldPid = (Get-Content -Raw -Encoding UTF8 $TtsPidFile).Trim()
    if ($oldPid -match '^\d+$') {
        Stop-Process -Id ([int]$oldPid) -Force -ErrorAction SilentlyContinue
        Start-Sleep -Milliseconds 400
    }
    Remove-Item -Force -ErrorAction SilentlyContinue $TtsPidFile
}

$Items = @("plugin.json", "mcp_config.json", "hooks.json", "assets", "bin", "hooks", "skills", "themes", "tts_service")
foreach ($item in $Items) {
    $src = Join-Path $RepoDir $item
    $dst = Join-Path $TargetDir $item
    if (Test-Path $src) {
        if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
        Copy-Item -Recurse -Force $src $dst
    }
}

# Configure Windows UTF-8 Python launcher cleanly in mcp_config.json and hooks.json
$mcpPath = Join-Path $TargetDir "mcp_config.json"
if (Test-Path $mcpPath) {
    $mcpCfg = Get-Content -Raw -Encoding UTF8 $mcpPath | ConvertFrom-Json
    $srv = $mcpCfg.mcpServers.amadeus
    if ($PythonCmd -eq "py") {
        $srv.command = "py"
        $srv.args = @("-3", "-X", "utf8") + @($srv.args | Where-Object { $_ -notin @("-3", "-X", "utf8") })
    } else {
        $srv.command = $PythonCmd
        $srv.args = @("-X", "utf8") + @($srv.args | Where-Object { $_ -notin @("-X", "utf8") })
    }
    $srv | Add-Member -NotePropertyName "env" -NotePropertyValue ([ordered]@{ PYTHONUTF8 = "1"; PYTHONIOENCODING = "utf-8" }) -Force
    $mcpCfg | ConvertTo-Json -Depth 10 | Set-Content -Path $mcpPath -Encoding UTF8
}

$hooksPath = Join-Path $TargetDir "hooks.json"
if (Test-Path $hooksPath) {
    $hookCmd = if ($PythonCmd -eq "py") { "py -3 -X utf8 hooks\\amadeus-hook.py" } else { "$PythonCmd -X utf8 hooks\\amadeus-hook.py" }
    $content = Get-Content -Raw -Encoding UTF8 $hooksPath
    $updated = $content.Replace("/usr/bin/python3 ./hooks/amadeus-hook.py", $hookCmd).Replace("/usr/bin/python ./hooks/amadeus-hook.py", $hookCmd)
    Set-Content -Path $hooksPath -Value $updated -Encoding UTF8 -NoNewline
}

Write-Host "Installed Amadeus Kurisu plugin v7.0.0 to: $TargetDir (Python: $PythonCmd)" -ForegroundColor Green
Write-Host "Next steps in Antigravity:"
Write-Host "  1. Open Settings > Appearance > Preset and apply theme 'Amadeus Kurisu'."
Write-Host "  2. Open the Side Pane (+) or Left Sidebar -> 'Amadeus Kurisu' (refresh MCP Servers once)."
Write-Host "  3. Type /amadeus in chat to talk with Amadeus Makise Kurisu. El Psy Kongroo."
