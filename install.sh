#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${HOME}/.gemini/config/plugins/steins-gate"

PYTHON_BIN=""
for candidate in python3 /usr/bin/python3 /opt/homebrew/bin/python3 /usr/local/bin/python3; do
  if command -v "${candidate}" >/dev/null 2>&1; then
    if "${candidate}" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
      PYTHON_BIN="$(command -v "${candidate}")"
      break
    fi
  fi
done

if [ -z "${PYTHON_BIN}" ]; then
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

# If python3 is only installed outside standard GUI PATH (/usr/bin:/bin), pin the resolved interpreter
# in the installed copies so Antigravity Desktop always finds Python 3.9+ cleanly.
case "${PYTHON_BIN}" in
  /usr/bin/python3|/bin/python3)
    ;;
  *)
    "${PYTHON_BIN}" - "${TARGET_DIR}" "${PYTHON_BIN}" <<'PY'
import json, pathlib, shlex, sys

target = pathlib.Path(sys.argv[1])
py_bin = sys.argv[2]

mcp_path = target / "mcp_config.json"
mcp_cfg = json.loads(mcp_path.read_text(encoding="utf-8"))
mcp_cfg["mcpServers"]["amadeus"]["command"] = py_bin
mcp_path.write_text(json.dumps(mcp_cfg, indent=2) + "\n", encoding="utf-8")

hooks_path = target / "hooks.json"
hooks_cfg = json.loads(hooks_path.read_text(encoding="utf-8"))
quoted_cmd = f"{shlex.quote(py_bin)} ./hooks/amadeus-hook.py"

def rewrite_hooks(node):
    if isinstance(node, list):
        for item in node:
            rewrite_hooks(item)
    elif isinstance(node, dict):
        if node.get("type") == "command" and isinstance(node.get("command"), str):
            if "amadeus-hook.py" in node["command"]:
                node["command"] = quoted_cmd
        for val in node.values():
            rewrite_hooks(val)

rewrite_hooks(hooks_cfg)
hooks_path.write_text(json.dumps(hooks_cfg, indent=2) + "\n", encoding="utf-8")
PY
    ;;
esac

chmod +x "${TARGET_DIR}/bin/amadeus-mcp-server.py" "${TARGET_DIR}/hooks/amadeus-hook.py"

echo "Installed Amadeus Kurisu plugin v7.2.0 to: ${TARGET_DIR} (Python: ${PYTHON_BIN})"
echo "Next steps in Antigravity:"
echo "  1. Open Settings > Appearance > Preset (or Plugins > Amadeus Kurisu) and apply theme 'Amadeus Kurisu'."
echo "  2. Open the Side Pane (+) or Left Sidebar -> 'Amadeus Kurisu' (refresh MCP Servers or restart once if newly installed)."
echo "  3. Type /amadeus in chat to talk with Amadeus Makise Kurisu. El Psy Kongroo."
