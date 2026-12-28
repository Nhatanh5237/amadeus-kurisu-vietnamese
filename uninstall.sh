#!/usr/bin/env bash
set -euo pipefail

KEEP_DATA=false
if [ "${1:-}" = "--keep-data" ]; then
  KEEP_DATA=true
fi

TARGET_DIR="${HOME}/.gemini/config/plugins/steins-gate"

if [ ! -d "${TARGET_DIR}" ]; then
  echo "Amadeus Kurisu plugin is not installed at: ${TARGET_DIR}"
  exit 0
fi

if [ "${KEEP_DATA}" = true ]; then
  for item in plugin.json mcp_config.json hooks.json assets bin hooks skills themes; do
    rm -rf "${TARGET_DIR:?}/${item}"
  done
  echo "Removed Amadeus Kurisu plugin files from: ${TARGET_DIR} (preserved .data state)"
else
  rm -rf "${TARGET_DIR}"
  echo "Removed Amadeus Kurisu plugin completely from: ${TARGET_DIR}"
fi

echo "Next steps:"
echo "  1. Restart Antigravity (or refresh MCP Servers) to complete cleanup."
echo "  2. Optionally switch your theme back in Settings > Appearance > Preset."
