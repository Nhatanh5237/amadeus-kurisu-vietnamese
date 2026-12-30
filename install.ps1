# PowerShell installer for Amadeus Kurisu — Steins;Gate 0 (v7.4.0) on Windows
$ErrorActionPreference = "Stop"

$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TargetDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\steins-gate"

function Resolve-Python39 {
    $candidates = @(
        @{ Cmd = "py";      Args = @("-3") },
        @{ Cmd = "python";  Args = @() },
        @{ Cmd = "python3"; Args = @() }
    )
    foreach ($cand in $candidates) {
        if (-not (Get-Command $cand.Cmd -ErrorAction SilentlyContinue)) {
            continue
        }
        try {
            $probeArgs = @($cand.Args) + @("-c", "import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1);")
            & $cand.Cmd @probeArgs 2>$null | Out-Null
            if ($LASTEXITCODE -eq 0) {
                $exeArgs = @($cand.Args) + @("-c", "import sys; print(sys.executable)")
                $exePath = (& $cand.Cmd @exeArgs 2>$null | Select-Object -First 1).Trim()
                if ($exePath -and (Test-Path $exePath)) {
                    return $exePath
                }
            }
        } catch {
            continue
        }
    }
    return $null
}

$PythonExe = Resolve-Python39
if (-not $PythonExe) {
    Write-Error "Python 3.9+ is required to run the Amadeus MCP server and hooks. Install Python from python.org and ensure it is on PATH."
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

# Configure installed mcp_config.json & hooks.json cleanly with the verified Windows Python executable
$McpPath = Join-Path $TargetDir "mcp_config.json"
if (Test-Path $McpPath) {
    $mcpCfg = Get-Content -Raw -Encoding UTF8 $McpPath | ConvertFrom-Json
    $srv = $mcpCfg.mcpServers.amadeus
    $srv.command = $PythonExe
    $srv | Add-Member -NotePropertyName "env" -NotePropertyValue ([ordered]@{ PYTHONUTF8 = "1"; PYTHONIOENCODING = "utf-8" }) -Force
    $mcpJson = $mcpCfg | ConvertTo-Json -Depth 10
    [System.IO.File]::WriteAllText($McpPath, $mcpJson + "`n", (New-Object System.Text.UTF8Encoding($false)))
}

$HooksPath = Join-Path $TargetDir "hooks.json"
if (Test-Path $HooksPath) {
    $hookCmd = "`"$PythonExe`" ./hooks/amadeus-hook.py"
    $hooksCfg = Get-Content -Raw -Encoding UTF8 $HooksPath | ConvertFrom-Json

    function Update-HookCommands($node) {
        if ($null -eq $node) { return }
        if ($node -is [System.Collections.IEnumerable] -and -not ($node -is [string])) {
            foreach ($el in $node) { Update-HookCommands $el }
            return
        }
        if ($node.PSObject -and $node.PSObject.Properties) {
            if ($node.PSObject.Properties["type"] -and $node.type -eq "command" -and $node.PSObject.Properties["command"]) {
                if ([string]$node.command -like "*amadeus-hook.py*") {
                    $node.command = $hookCmd
                }
            }
            foreach ($prop in $node.PSObject.Properties) {
                Update-HookCommands $prop.Value
            }
        }
    }

    Update-HookCommands $hooksCfg
    $hooksJson = $hooksCfg | ConvertTo-Json -Depth 12
    [System.IO.File]::WriteAllText($HooksPath, $hooksJson + "`n", (New-Object System.Text.UTF8Encoding($false)))
}

Write-Host "Installed Amadeus Kurisu plugin v7.4.0 to: $TargetDir" -ForegroundColor Green
Write-Host "Resolved Python 3.9+ executable: $PythonExe" -ForegroundColor Cyan
Write-Host "Next steps in Antigravity:"
Write-Host "  1. Open Settings > Appearance > Preset and apply theme 'Amadeus Kurisu'."
Write-Host "  2. Open the Side Pane (+) or Left Sidebar -> 'Amadeus Kurisu' (refresh MCP Servers once)."
Write-Host "  3. Type /amadeus in chat to talk with Amadeus Makise Kurisu. El Psy Kongroo."
