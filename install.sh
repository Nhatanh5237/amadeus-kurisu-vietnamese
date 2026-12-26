#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${HOME}/.gemini/config/plugins/steins-gate"

if ! command -v /usr/bin/python3 >/dev/null 2>&1 && ! command -v python3 >/dev/null 2>&1; then
  echo "Error: Python 3.9+ is required to run the Amadeus MCP server and hooks." >&2
  exit 1
fi

mkdir -p "${TARGET_DIR}"

for item in plugin.json mcp_config.json hooks.json assets bin hooks skills themes; do
  if [ -e "${REPO_DIR}/${item}" ]; then
    rm -rf "${TARGET_DIR:?}/${item}"
    cp -R "${REPO_DIR}/${item}" "${TARGET_DIR}/${item}"
  fi
done

chmod +x "${TARGET_DIR}/bin/amadeus-mcp-server.py" "${TARGET_DIR}/hooks/amadeus-hook.py"

echo "Installed Amadeus Kurisu plugin v5.8.0 to: ${TARGET_DIR}"
echo "Next steps in Antigravity:"
echo "  1. Open Settings > Appearance > Preset (or Plugins > Amadeus Kurisu) and apply theme 'Amadeus Kurisu'."
echo "  2. Open the Side Pane (+) or Left Sidebar -> 'Amadeus Kurisu' (refresh MCP Servers or restart once if newly installed)."
echo "  3. Type /amadeus in chat to talk with Amadeus Makise Kurisu. El Psy Kongroo."
