# PowerShell uninstaller for Amadeus Kurisu — Steins;Gate 0 (v7.2.0) on Windows
param(
    [switch]$KeepData
)

$ErrorActionPreference = "Stop"

$TargetDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\steins-gate"

if (-not (Test-Path $TargetDir)) {
    Write-Host "Amadeus Kurisu plugin is not installed at: $TargetDir" -ForegroundColor Yellow
    exit 0
}

try {
    if ($KeepData) {
        $Items = @("plugin.json", "mcp_config.json", "hooks.json", "assets", "bin", "hooks", "skills", "themes")
        foreach ($item in $Items) {
            $path = Join-Path $TargetDir $item
            if (Test-Path $path) {
                Remove-Item -Recurse -Force $path
            }
        }
        Write-Host "Removed Amadeus Kurisu plugin files from: $TargetDir (preserved .data state)" -ForegroundColor Green
    } else {
        Remove-Item -Recurse -Force $TargetDir
        Write-Host "Removed Amadeus Kurisu plugin completely from: $TargetDir" -ForegroundColor Green
    }
    Write-Host "Next steps:"
    Write-Host "  1. Refresh MCP Servers or restart Google Antigravity to complete cleanup."
    Write-Host "  2. Optionally switch your theme back in Settings > Appearance > Preset."
} catch {
    Write-Error "Failed to remove '$TargetDir': $($_.Exception.Message)`nIf Antigravity is currently running the Amadeus MCP server, close Antigravity (or refresh MCP Servers) and re-run .\uninstall.ps1."
    exit 1
}
