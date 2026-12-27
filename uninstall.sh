#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${HOME}/.gemini/config/plugins/steins-gate"

if [ -d "${TARGET_DIR}" ]; then
  rm -rf "${TARGET_DIR}"
  echo "Removed Amadeus Kurisu plugin from: ${TARGET_DIR}"
  echo "Restart Antigravity (or refresh MCP Servers) to complete cleanup."
else
  echo "Amadeus Kurisu plugin is not installed at: ${TARGET_DIR}"
fi
