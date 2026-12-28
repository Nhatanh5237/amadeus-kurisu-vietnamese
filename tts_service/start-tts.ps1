<#
.SYNOPSIS
    Khởi động Amadeus Kurisu TTS Microservice (mặc định: hf_space — 0 tốn VRAM, không cần pip install).

.EXAMPLE
    .\tts_service\start-tts.ps1
    .\tts_service\start-tts.ps1 -Backend local
    .\tts_service\start-tts.ps1 -Backend custom_http -RemoteUrl "https://your-colab-tunnel/tts"
#>
[CmdletBinding()]
param(
    [ValidateSet("hf_space", "local", "custom_http")]
    [string]$Backend = "hf_space",
    [int]$Port = 8765,
    [string]$RemoteUrl = "",
    [string]$HfToken = ""
)

$ErrorActionPreference = "Stop"

if ($RemoteUrl) { $env:TTS_REMOTE_URL = $RemoteUrl }
if ($HfToken) { $env:HF_TOKEN = $HfToken }

$PythonCmd = $null
if ($Backend -eq "local" -and (Test-Path "E:\amadeus-tts\env\python.exe")) {
    $PythonCmd = "E:\amadeus-tts\env\python.exe"
    $env:TTS_MODEL_ID = "E:\amadeus-tts\model"
    $env:HF_HOME = "E:\amadeus-tts\hf_cache"
    $env:TORCH_HOME = "E:\amadeus-tts\torch_cache"
    $env:TMP = "E:\amadeus-tts\tmp"
    $env:TEMP = "E:\amadeus-tts\tmp"
} else {
    foreach ($cand in @("py", "python", "python3")) {
        if (Get-Command $cand -ErrorAction SilentlyContinue) {
            $PythonCmd = $cand
            break
        }
    }
}
if (-not $PythonCmd) {
    Write-Error "Không tìm thấy Python 3.9+ trong PATH."
    exit 1
}

$ScriptPath = Join-Path $PSScriptRoot "server.py"
Write-Host "==> Starting Amadeus TTS Service ($Backend) on http://127.0.0.1:$Port ..." -ForegroundColor Cyan

if ($PythonCmd -eq "py") {
    & py -3 -X utf8 $ScriptPath --backend $Backend --port $Port
} else {
    & $PythonCmd -X utf8 $ScriptPath --backend $Backend --port $Port
}
