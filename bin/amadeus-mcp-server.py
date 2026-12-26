#!/usr/bin/env python3
"""Zero-dependency Python 3 MCP Server for the Amadeus Kurisu Interactive MCP App."""

import argparse
import json
import os
import pathlib
import signal
import sys
import tempfile
import time

APP_URI = "ui://amadeus/app.html"
SERVER_INFO = {"name": "amadeus", "version": "5.4.0"}

WORLDLINES = {
    "1.048596": "Steins Gate",
    "1.130205": "Beta Attractor Field",
    "0.571024": "Alpha Attractor Field",
    "0.000000": "Divergence Origin",
    "1.048599": "Amadeus Synchronization",
}

VALID_MOODS = {"attentive", "smile", "speaking", "tsundere", "focused", "blush"}
VALID_VOICES = {
    "", "hello", "headpat", "christina", "focus", "error", "done",
    "greeting_short", "intro", "experiment", "chotto", "mou",
    "christina_only", "dkpepper", "hmm", "logic", "show_data",
    "error_short", "done_short", "el_psy_kongroo",
    "work_hypothesis", "work_break", "work_deadline",
    "work_calculating", "work_praise", "work_wrapup",
}


def default_state() -> dict:
    return {
        "mood": "focused",
        "line": "「よし、まずは仮説を立てて検証に入りましょう。」 — Được rồi, trước tiên hãy lập giả thuyết rồi bắt đầu kiểm chứng nào.",
        "voiceKey": "work_hypothesis",
        "voiceNonce": 0,
        "worldline": "1.048596",
        "worldlineName": "Steins Gate",
        "syncPercent": 99.94,
        "interactions": 0,
        "workMode": True,
        "soundEnabled": True,
        "hookSoundEnabled": False,
        "agentStatus": "standby",
        "lastEvent": "Boot",
        "lastTool": "",
        "updatedAt": time.time(),
        "log": [
            {"t": time.time(), "ev": "BOOT", "msg": "Khởi tạo lõi ký ức Makise Kurisu [004]"}
        ],
    }


def load_state(state_path: pathlib.Path) -> dict:
    st = default_state()
    if state_path.exists():
        try:
            saved = json.loads(state_path.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                st.update(saved)
        except Exception:
            pass
    return st


def save_state(state_path: pathlib.Path, state: dict) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".amadeus_", suffix=".tmp", dir=str(state_path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, indent=2)
        os.replace(tmp_name, state_path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass


def send_msg(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def send_result(req_id, result: dict) -> None:
    send_msg({"jsonrpc": "2.0", "id": req_id, "result": result})


def send_error(req_id, code: int, message: str) -> None:
    send_msg({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})


def build_tools_list() -> list:
    return [
        {
            "name": "open_amadeus",
            "title": "Amadeus Kurisu",
            "description": "Open the interactive Amadeus System (Makise Kurisu) companion UI in the side pane or sidebar. All parameters are optional.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "mood": {
                        "type": "string",
                        "enum": sorted(VALID_MOODS),
                        "description": "Optional initial expression for Kurisu.",
                    },
                    "message": {
                        "type": "string",
                        "description": "Optional greeting or dialogue line to display.",
                    },
                    "worldline": {
                        "type": "string",
                        "description": "Optional Divergence Meter value such as 1.048596.",
                    },
                },
                "additionalProperties": False,
            },
            "_meta": {
                "ui": {"resourceUri": APP_URI},
                "com.google.antigravity/ui": {
                    "entrypoints": [
                        {"type": "aux_pane", "title": "Amadeus Kurisu"},
                        {"type": "global", "title": "Amadeus Kurisu"},
                    ]
                },
            },
        },
        {
            "name": "amadeus_react",
            "title": "Update Amadeus Kurisu Expression",
            "description": "Update Amadeus Makise Kurisu's expression, spoken dialogue line, and optional worldline in the interactive Amadeus side pane while chatting.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "mood": {
                        "type": "string",
                        "enum": sorted(VALID_MOODS),
                        "description": "Kurisu's expression: attentive, smile, speaking, tsundere, focused, or blush.",
                    },
                    "message": {
                        "type": "string",
                        "description": "Dialogue line shown in Kurisu's Visual Novel subtitle box.",
                    },
                    "worldline": {
                        "type": "string",
                        "description": "Optional Divergence Meter value (e.g. 1.048596, 1.130205, 0.571024).",
                    },
                    "voice": {
                        "type": "string",
                        "enum": [
                            "hello", "headpat", "christina", "focus", "error", "done",
                            "greeting_short", "intro", "experiment", "chotto", "mou",
                            "christina_only", "dkpepper", "hmm", "logic", "show_data",
                            "error_short", "done_short", "el_psy_kongroo",
                            "work_hypothesis", "work_break", "work_deadline",
                            "work_calculating", "work_praise", "work_wrapup",
                        ],
                        "description": "Optional Japanese voice clip to play alongside Kurisu's reaction.",
                    },
                },
                "required": ["mood", "message"],
                "additionalProperties": False,
            },
            "_meta": {
                "ui": {"resourceUri": APP_URI},
                "com.google.antigravity/ui": {
                    "entrypoints": [
                        {"type": "aux_pane", "title": "Amadeus Kurisu"}
                    ]
                },
            },
        },
        {
            "name": "amadeus_sync",
            "title": "Sync Amadeus State",
            "description": "App-only state persistence and live hook polling for the Amadeus UI.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["poll", "interact", "settings"],
                    },
                    "mood": {"type": "string"},
                    "line": {"type": "string"},
                    "worldline": {"type": "string"},
                    "eventLabel": {"type": "string"},
                    "soundEnabled": {"type": "boolean"},
                    "hookSoundEnabled": {"type": "boolean"},
                },
                "additionalProperties": True,
            },
            "_meta": {
                "ui": {"visibility": ["app"]}
            },
        },
    ]


def handle_tool_call(name: str, args: dict, state_path: pathlib.Path) -> dict:
    args = args if isinstance(args, dict) else {}
    state = load_state(state_path)
    now = time.time()

    if name in ("open_amadeus", "amadeus_react"):
        mood = args.get("mood")
        message = args.get("message")
        worldline = args.get("worldline")
        voice = args.get("voice")
        changed = False

        if mood in VALID_MOODS:
            state["mood"] = mood
            changed = True
        if isinstance(message, str) and message.strip():
            state["line"] = message.strip()[:280]
            changed = True
        if isinstance(worldline, str) and worldline.strip():
            wl = worldline.strip()[:12]
            state["worldline"] = wl
            state["worldlineName"] = WORLDLINES.get(wl, "Custom Worldline")
            changed = True
        if isinstance(voice, str) and voice in VALID_VOICES and voice:
            state["voiceKey"] = voice
            state["voiceNonce"] = int(state.get("voiceNonce") or 0) + 1
            state["lastVoiceAt"] = now
            changed = True

        if changed:
            state["updatedAt"] = now
            state["lastEvent"] = "AgentReact" if name == "amadeus_react" else "Open"
            log = state.get("log") if isinstance(state.get("log"), list) else []
            log.append({"t": now, "ev": "AMADEUS", "msg": state["line"][:64]})
            state["log"] = log[-14:]
            save_state(state_path, state)
        elif not state_path.exists():
            save_state(state_path, state)

        summary = (
            f"Amadeus Kurisu [{state['mood']}] (WL {state['worldline']}): {state['line']}"
        )
        return {
            "content": [{"type": "text", "text": summary}],
            "structuredContent": state,
        }

    if name == "amadeus_sync":
        action = str(args.get("action") or "poll")
        if action == "interact":
            mood = args.get("mood")
            line = args.get("line")
            worldline = args.get("worldline")
            ev_label = str(args.get("eventLabel") or "TOUCH")[:12]

            if mood in VALID_MOODS:
                state["mood"] = mood
            if isinstance(line, str) and line.strip():
                state["line"] = line.strip()[:280]
            if isinstance(worldline, str) and worldline.strip():
                wl = worldline.strip()[:12]
                state["worldline"] = wl
                state["worldlineName"] = WORLDLINES.get(wl, "Custom Worldline")
            if isinstance(args.get("voiceKey"), str) and args["voiceKey"] in VALID_VOICES:
                state["voiceKey"] = args["voiceKey"]

            state["interactions"] = int(state.get("interactions", 0)) + 1
            sync_val = min(99.99, round(float(state.get("syncPercent", 99.94)) + 0.01, 2))
            state["syncPercent"] = sync_val
            state["updatedAt"] = now
            state["lastEvent"] = f"User:{ev_label}"
            log = state.get("log") if isinstance(state.get("log"), list) else []
            log.append({"t": now, "ev": ev_label, "msg": state["line"][:64]})
            state["log"] = log[-14:]
            save_state(state_path, state)
        elif action == "settings":
            if isinstance(args.get("workMode"), bool):
                state["workMode"] = args["workMode"]
            if isinstance(args.get("soundEnabled"), bool):
                state["soundEnabled"] = args["soundEnabled"]
            if isinstance(args.get("hookSoundEnabled"), bool):
                state["hookSoundEnabled"] = args["hookSoundEnabled"]
                if not args["hookSoundEnabled"]:
                    pid_file = state_path.parent / "amadeus_afplay.pid"
                    if pid_file.exists():
                        try:
                            os.kill(int(pid_file.read_text(encoding="utf-8").strip()), signal.SIGTERM)
                        except Exception:
                            pass
            state["updatedAt"] = now
            save_state(state_path, state)

        return {
            "content": [{"type": "text", "text": "ok"}],
            "structuredContent": state,
        }

    return {
        "isError": True,
        "content": [{"type": "text", "text": f"Unknown tool: {name}"}],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--plugin_root", default=str(pathlib.Path(__file__).resolve().parent.parent))
    parser.add_argument("--data_dir", default=str(pathlib.Path(__file__).resolve().parent.parent / ".data"))
    parser.add_argument("--app_html", default=os.environ.get("AMADEUS_APP_HTML", ""))
    ns, _ = parser.parse_known_args()

    plugin_root = pathlib.Path(ns.plugin_root)
    data_dir = pathlib.Path(ns.data_dir)
    state_path = data_dir / "amadeus_state.json"
    html_path = pathlib.Path(ns.app_html) if ns.app_html else (plugin_root / "assets" / "amadeus-app.html")

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue

        req_id = msg.get("id")
        method = msg.get("method")
        params = msg.get("params") or {}

        # Notifications have no id -> no response
        if req_id is None:
            continue

        if method == "initialize":
            client_ver = str(params.get("protocolVersion") or "2025-06-18")
            send_result(
                req_id,
                {
                    "protocolVersion": client_ver,
                    "capabilities": {
                        "tools": {"listChanged": False},
                        "resources": {"subscribe": False, "listChanged": False},
                    },
                    "serverInfo": SERVER_INFO,
                },
            )
        elif method == "ping":
            send_result(req_id, {})
        elif method == "tools/list":
            send_result(req_id, {"tools": build_tools_list()})
        elif method == "tools/call":
            t_name = str(params.get("name") or "")
            t_args = params.get("arguments") or {}
            res = handle_tool_call(t_name, t_args, state_path)
            send_result(req_id, res)
        elif method == "resources/list":
            send_result(
                req_id,
                {
                    "resources": [
                        {
                            "uri": APP_URI,
                            "name": "Amadeus Kurisu Interactive Terminal",
                            "description": "Interactive Steins;Gate 0 Amadeus Makise Kurisu companion view.",
                            "mimeType": "text/html;profile=mcp-app",
                            "_meta": {"ui": {"prefersBorder": False}},
                        }
                    ]
                },
            )
        elif method == "resources/read":
            uri = str(params.get("uri") or "")
            if uri != APP_URI:
                send_error(req_id, -32602, f"Unknown resource URI: {uri}")
            elif not html_path.exists():
                send_error(req_id, -32603, f"App HTML missing at {html_path}")
            else:
                html_text = html_path.read_text(encoding="utf-8")
                send_result(
                    req_id,
                    {
                        "contents": [
                            {
                                "uri": APP_URI,
                                "mimeType": "text/html;profile=mcp-app",
                                "text": html_text,
                                "_meta": {"ui": {"prefersBorder": False}},
                            }
                        ]
                    },
                )
        else:
            send_error(req_id, -32601, f"Method not found: {method}")


if __name__ == "__main__":
    main()
