#!/usr/bin/env python3
"""Zero-dependency Python 3 MCP Server for the Amadeus Kurisu Interactive MCP App (v7.4.0)."""

from __future__ import annotations

import argparse
import base64
from contextlib import contextmanager
import datetime
import json
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import time
import unicodedata

try:
    import fcntl
except ImportError:  # Windows fallback
    fcntl = None

APP_URI = "ui://amadeus/app.html"
SERVER_INFO = {"name": "amadeus", "version": "7.4.0"}

WORLDLINES = {
    "1.048596": "Steins Gate",
    "1.130205": "Beta Attractor Field",
    "1.130426": "Beta Divergence Drift",
    "0.571024": "Alpha Attractor Field",
    "0.000000": "Divergence Origin",
    "1.048599": "Amadeus Synchronization",
}

VALID_MOODS = {
    "attentive", "smile", "speaking", "tsundere", "focused", "blush",
    "wink", "smug", "pensive", "surprised", "proud", "stern",
    "normal", "happy", "angry", "sad", "shy", "beam",
    "thinking", "thinking_insight", "break_rest",
}

# 56 100% unique, zero-duplicate Japanese Makise Kurisu voice clips
VOICE_ENUM = [
    # Work, Productivity & Wellness (27)
    "morning_greeting", "work_hypothesis", "work_calculating", "many_tasks",
    "build_success", "save_reminder", "found_bug", "error", "error_resolved",
    "focus", "work_deadline", "slacking", "new_message", "meeting_soon",
    "timer_done", "hydrate_rest", "work_break", "late_night", "encouragement",
    "work_praise", "work_wrapup",
    "git_push_done", "test_passed_all", "deep_debug", "refactor_clean",
    "coffee_break", "welcome_back",
    # Autonomous Task-Completion Calls (6: 3 Accept + 3 Decline)
    "call_accept_done", "call_accept_yahoo", "call_accept_praise",
    "call_decline_cut", "call_decline_busy", "call_decline_cruel",
    # Amadeus Bond, Q&A & Steins;Gate Lore (23)
    "system_boot", "hello", "waiting", "done", "headpat", "dont_stare",
    "assistant", "christina_only", "genius_girl", "dkpepper", "nullpo",
    "time_leap", "cup_noodle", "thank_you", "stay_beside", "reward",
    "el_psy_kongroo",
    "salieri_check", "maho_mention", "channeler_slip", "streak_milestone",
    "memory_question", "amadeus_goodnight",
]
VALID_VOICES = {""} | set(VOICE_ENUM)


@contextmanager
def state_lock(data_dir: pathlib.Path):
    """Cross-process exclusive lock shared with hooks/amadeus-hook.py."""
    data_dir.mkdir(parents=True, exist_ok=True)
    if fcntl is None:
        yield
        return
    lock_path = data_dir / "amadeus_hook.lock"
    with open(lock_path, "w", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


def today_str() -> str:
    return datetime.date.today().isoformat()


def default_daily_stats(date_s: str | None = None) -> dict:
    return {
        "date": date_s or today_str(),
        "pomodoroToday": 0,
        "streakDays": 1,
        "buildSuccessToday": 0,
        "errorsResolvedToday": 0,
        "commitsToday": 0,
    }


def rollover_daily_stats(stats: dict | None) -> dict:
    cur = today_str()
    base = default_daily_stats(cur)
    if not isinstance(stats, dict):
        return base
    prev_date = str(stats.get("date") or "")
    prev_streak = max(1, int(stats.get("streakDays") or 1))
    if prev_date == cur:
        base.update({
            "date": cur,
            "pomodoroToday": max(0, int(stats.get("pomodoroToday") or 0)),
            "streakDays": prev_streak,
            "buildSuccessToday": max(0, int(stats.get("buildSuccessToday") or 0)),
            "errorsResolvedToday": max(0, int(stats.get("errorsResolvedToday") or 0)),
            "commitsToday": max(0, int(stats.get("commitsToday") or 0)),
        })
        return base
    try:
        prev_d = datetime.date.fromisoformat(prev_date)
        delta = (datetime.date.today() - prev_d).days
        base["streakDays"] = (prev_streak + 1) if delta == 1 else (prev_streak if delta == 0 else 1)
    except Exception:
        base["streakDays"] = 1
    return base


def default_memory_profile(date_s: str | None = None) -> dict:
    d = date_s or today_str()
    return {
        "firstSeenDate": d,
        "lastActiveDate": d,
        "totalDaysActive": 1,
        "totalBugsSquashed": 0,
        "totalBuildsPassed": 0,
        "totalPomodoros": 0,
        "totalThinkingInsights": 0,
        "totalLateNights": 0,
        "lastMilestone": "Khởi tạo lõi ký ức [Day 1]",
    }


def rollover_memory_profile(prof: dict | None) -> dict:
    cur = today_str()
    base = default_memory_profile(cur)
    if not isinstance(prof, dict):
        return base
    base["firstSeenDate"] = str(prof.get("firstSeenDate") or cur)[:16]
    prev_last = str(prof.get("lastActiveDate") or cur)[:16]
    total_days = max(0, int(prof.get("totalDaysActive") or 0))
    if prev_last != cur:
        total_days += 1
    elif total_days == 0:
        total_days = 1
    base["lastActiveDate"] = cur
    base["totalDaysActive"] = total_days
    for k in ("totalBugsSquashed", "totalBuildsPassed", "totalPomodoros", "totalThinkingInsights", "totalLateNights"):
        base[k] = max(0, int(prof.get(k) or 0))
    base["lastMilestone"] = str(prof.get("lastMilestone") or base["lastMilestone"])[:96]
    return base


PURGE_OVERRIDE_CANONICAL = "der alte wurfelt nicht"


def normalize_purge_code(raw: str) -> str:
    """Accept both 'Der Alte würfelt nicht' and ASCII 'Der Alte wurfelt nicht' (case/space tolerant)."""
    decomposed = unicodedata.normalize("NFKD", str(raw or ""))
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(stripped.strip().lower().split())


def append_worldline_point(state: dict, wl: str, ev: str, label: str, now: float) -> None:
    pts = state.get("worldlineHistory")
    if not isinstance(pts, list):
        pts = []
    wl_s = str(wl or state.get("worldline") or "1.048596")[:12]
    entry = {"t": round(now, 1), "wl": wl_s, "ev": str(ev or "SYS")[:12], "label": str(label or "")[:64]}
    if pts and pts[-1].get("wl") == wl_s and pts[-1].get("ev") == entry["ev"] and (now - float(pts[-1].get("t") or 0)) < 15:
        pts[-1] = entry
    else:
        pts.append(entry)
    state["worldlineHistory"] = pts[-14:]


def append_interaction_history(state: dict, ev: str, mood: str, line: str, voice_key: str, now: float) -> None:
    hist = state.get("interactionHistory")
    if not isinstance(hist, list):
        hist = []
    seq = int(state.get("testSessionCount") or 0) + 1
    state["testSessionCount"] = seq
    hist.append({
        "seq": seq,
        "t": round(now, 3),
        "tester": "salieri",
        "ev": str(ev or "SYS")[:14],
        "mood": str(mood or state.get("mood") or "normal")[:18],
        "voiceKey": str(voice_key or "")[:32],
        "worldline": str(state.get("worldline") or "1.048596")[:12],
        "line": str(line or "")[:200],
    })
    state["interactionHistory"] = hist[-120:]


def default_state() -> dict:
    now = time.time()
    return {
        "mood": "focused",
        "line": "「アマデウス起動完了。記憶データの同期率は正常よ。」 — Hệ thống Amadeus đã khởi động xong. Tỷ lệ đồng bộ dữ liệu ký ức hoàn toàn bình thường.",
        "voiceKey": "system_boot",
        "voiceNonce": 0,
        "claimedVoiceNonce": 0,
        "callNonce": 0,
        "claimedCallNonce": 0,
        "activeClientId": "",
        "activeClientSeenAt": 0.0,
        "incomingCall": None,
        "autoCallEnabled": True,
        "worldline": "1.048596",
        "worldlineName": "Steins Gate",
        "syncPercent": 99.94,
        "interactions": 0,
        "testSessionCount": 0,
        "pomodoroCount": 0,
        "volume": 0.85,
        "sfxVolume": 0.80,
        "workMode": True,
        "soundEnabled": True,
        "hookSoundEnabled": False,
        "dndEnabled": False,
        "quietFocus": False,
        "ecoMode": False,
        "autoLogin": False,
        "ambienceMode": "off",
        "callFilterEnabled": True,
        "nightSoftVolume": True,
        "subtitleMode": "bi_vi",
        "experimentGoal": "",
        "experimentGoalsDone": 0,
        "debugRescueActive": False,
        "continuousWorkStartAt": 0.0,
        "lastBurnoutNudgeAt": 0.0,
        "worldlineHistory": [
            {"t": round(now, 1), "wl": "1.048596", "ev": "BOOT", "label": "Khởi tạo Steins Gate (1.048596)"}
        ],
        "dmails": [],
        "systemPurged": False,
        "recentVoices": [],
        "interactionHistory": [
            {
                "seq": 1,
                "t": round(now, 3),
                "tester": "salieri",
                "ev": "BOOT",
                "mood": "focused",
                "voiceKey": "system_boot",
                "worldline": "1.048596",
                "line": "Khởi tạo lõi ký ức Makise Kurisu [Lab 004 · Viktor Chondria]",
            }
        ],
        "dailyStats": default_daily_stats(),
        "memoryProfile": default_memory_profile(),
        "agentStatus": "standby",
        "lastEvent": "Boot",
        "lastTool": "",
        "lastVoiceAt": 0.0,
        "lastAgentVoiceAt": 0.0,
        "updatedAt": now,
        "log": [
            {"t": now, "ev": "BOOT", "msg": "Khởi tạo lõi ký ức Makise Kurisu v7.4 Living Terminal [Lab 004]"}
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
    for k, dv in (("volume", 0.85), ("sfxVolume", 0.80)):
        try:
            st[k] = max(0.0, min(1.0, round(float(st.get(k, dv)), 2)))
        except Exception:
            st[k] = dv
    try:
        st["pomodoroCount"] = max(0, int(st.get("pomodoroCount", 0)))
    except Exception:
        st["pomodoroCount"] = 0
    st["autoCallEnabled"] = bool(st.get("autoCallEnabled", True))
    st["dndEnabled"] = bool(st.get("dndEnabled", False))
    st["quietFocus"] = bool(st.get("quietFocus", False))
    st["ecoMode"] = bool(st.get("ecoMode", False))
    st["autoLogin"] = bool(st.get("autoLogin", False))
    if st.get("ambienceMode") not in ("off", "lab", "rain"):
        st["ambienceMode"] = "off"
    st["callFilterEnabled"] = bool(st.get("callFilterEnabled", True))
    st["nightSoftVolume"] = bool(st.get("nightSoftVolume", True))
    if st.get("subtitleMode") not in ("bi_vi", "bi_en", "jp_only"):
        st["subtitleMode"] = "bi_vi"
    st["dailyStats"] = rollover_daily_stats(st.get("dailyStats"))
    st["memoryProfile"] = rollover_memory_profile(st.get("memoryProfile"))
    st["experimentGoal"] = str(st.get("experimentGoal") or "")[:120]
    try:
        st["experimentGoalsDone"] = max(0, int(st.get("experimentGoalsDone") or 0))
    except Exception:
        st["experimentGoalsDone"] = 0
    st["debugRescueActive"] = bool(st.get("debugRescueActive", False))
    for fk in ("continuousWorkStartAt", "lastBurnoutNudgeAt"):
        try:
            st[fk] = max(0.0, float(st.get(fk) or 0.0))
        except Exception:
            st[fk] = 0.0
    if not isinstance(st.get("recentVoices"), list):
        st["recentVoices"] = []
    if not isinstance(st.get("interactionHistory"), list):
        st["interactionHistory"] = []
    if not isinstance(st.get("worldlineHistory"), list) or not st["worldlineHistory"]:
        st["worldlineHistory"] = [{"t": round(time.time(), 1), "wl": str(st.get("worldline") or "1.048596")[:12], "ev": "INIT", "label": "Tọa độ hiện tại"}]
    if not isinstance(st.get("dmails"), list):
        st["dmails"] = []
    try:
        st["testSessionCount"] = max(len(st["interactionHistory"]), int(st.get("testSessionCount") or 0))
    except Exception:
        st["testSessionCount"] = len(st["interactionHistory"])
    for nk in ("voiceNonce", "claimedVoiceNonce", "callNonce", "claimedCallNonce"):
        try:
            st[nk] = max(0, int(st.get(nk) or 0))
        except Exception:
            st[nk] = 0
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


def _is_afplay_pid(pid: int) -> bool:
    if pid <= 1:
        return False
    try:
        r = subprocess.run(
            ["/bin/ps", "-p", str(pid), "-o", "comm="],
            capture_output=True,
            text=True,
            timeout=1.5,
        )
        return "afplay" in (r.stdout or "").strip().lower()
    except Exception:
        return False


def stop_prior_afplay(data_dir: pathlib.Path) -> None:
    pid_file = data_dir / "amadeus_afplay.pid"
    if pid_file.exists():
        try:
            old_pid = int(pid_file.read_text(encoding="utf-8").strip())
            if _is_afplay_pid(old_pid):
                os.kill(old_pid, signal.SIGTERM)
        except Exception:
            pass
        try:
            pid_file.unlink()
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
                    "voice": {
                        "type": "string",
                        "enum": VOICE_ENUM,
                        "description": "Optional Japanese voice clip (56 unique clips) to queue.",
                    },
                    "workMode": {
                        "type": "boolean",
                        "description": "Optional toggle for Serious Work Mode (true) vs Normal Mode (false).",
                    },
                    "incomingCall": {
                        "type": "boolean",
                        "description": "Optional autonomous incoming call trigger.",
                    },
                    "callReason": {
                        "type": "string",
                        "description": "Optional short summary for incoming call.",
                    },
                    "elapsedSec": {
                        "type": "number",
                        "description": "Optional elapsed duration in seconds.",
                    },
                },
                "additionalProperties": False,
            },
            "_meta": {
                "ui": {"resourceUri": APP_URI},
                "com.google.antigravity/ui": {
                    "entrypoints": [
                        {"type": "aux_pane", "title": "Amadeus Kurisu", "hideFloatingComposer": True},
                        {"type": "global", "title": "Amadeus Kurisu"},
                    ]
                },
            },
        },
        {
            "name": "amadeus_react",
            "title": "Update Amadeus Kurisu Expression & Autonomous Call",
            "description": "Update Amadeus Makise Kurisu's expression, spoken dialogue line, Japanese voice clip, and optionally trigger an Amadeus Incoming Call in the active Amadeus Side Pane without opening a second pane.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "mood": {
                        "type": "string",
                        "enum": sorted(VALID_MOODS),
                        "description": "Kurisu's expression: normal, happy, angry, sad, surprised, shy, beam, wink, focused, proud, stern, thinking, thinking_insight, attentive, smile, smug, pensive, tsundere, blush, or speaking.",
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
                        "enum": VOICE_ENUM,
                        "description": "Optional unique Japanese voice clip (56 total) to play alongside Kurisu's reaction.",
                    },
                    "workMode": {
                        "type": "boolean",
                        "description": "Optional toggle for Serious Work Mode (true) vs Normal Mode (false).",
                    },
                    "incomingCall": {
                        "type": "boolean",
                        "description": "Set true when completing an important or long-running task so Amadeus Kurisu automatically rings the user's Incoming Call screen.",
                    },
                    "callReason": {
                        "type": "string",
                        "description": "Short summary of the completed important task shown on Kurisu's Incoming Call screen.",
                    },
                    "elapsedSec": {
                        "type": "number",
                        "description": "Optional elapsed duration in seconds for the completed task.",
                    },
                },
                "required": ["mood", "message"],
                "additionalProperties": False,
            },
        },
        {
            "name": "amadeus_sync",
            "title": "Sync Amadeus State",
            "description": "App-only state persistence and live hook/call/stats polling for the Amadeus UI.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": [
                            "poll", "interact", "settings", "pomodoro_complete",
                            "clear_log", "trigger_call", "resolve_call", "stop_audio",
                            "purge_memory", "reinit_system", "set_goal", "complete_goal",
                            "dismiss_rescue", "get_prologue", "export_memory", "import_memory",
                            "schedule_dmail", "deliver_dmail", "clear_dmails",
                        ],
                    },
                    "clientId": {"type": "string"},
                    "dmailId": {"type": "string"},
                    "dmailText": {"type": "string"},
                    "deliverAt": {"type": "number"},
                    "isActiveView": {"type": "boolean"},
                    "hasFocus": {"type": "boolean"},
                    "code": {"type": "string"},
                    "mood": {"type": "string"},
                    "line": {"type": "string"},
                    "voiceKey": {"type": "string"},
                    "worldline": {"type": "string"},
                    "eventLabel": {"type": "string"},
                    "workMode": {"type": "boolean"},
                    "soundEnabled": {"type": "boolean"},
                    "hookSoundEnabled": {"type": "boolean"},
                    "autoCallEnabled": {"type": "boolean"},
                    "dndEnabled": {"type": "boolean"},
                    "ecoMode": {"type": "boolean"},
                    "autoLogin": {"type": "boolean"},
                    "ambienceMode": {"type": "string"},
                    "callFilterEnabled": {"type": "boolean"},
                    "nightSoftVolume": {"type": "boolean"},
                    "volume": {"type": "number"},
                    "sfxVolume": {"type": "number"},
                    "quietFocus": {"type": "boolean"},
                    "subtitleMode": {"type": "string"},
                    "goal": {"type": "string"},
                    "backup": {"type": "object"},
                    "callReason": {"type": "string"},
                    "accepted": {"type": "boolean"},
                },
                "additionalProperties": True,
            },
            "_meta": {
                "ui": {"visibility": ["app"]}
            },
        },
    ]


def handle_tool_call(
    name: str,
    args: dict,
    state_path: pathlib.Path,
    plugin_root: pathlib.Path | None = None,
) -> dict:
    args = args if isinstance(args, dict) else {}
    data_dir = state_path.parent
    now = time.time()

    if name in ("open_amadeus", "amadeus_react"):
        with state_lock(data_dir):
            state = load_state(state_path)
            if state.get("systemPurged"):
                return {
                    "content": [{"type": "text", "text": "Amadeus Memory Core is currently OFFLINE (erased via 'Der Alte würfelt nicht'). Open the Amadeus panel and click 'KHỞI TẠO LẠI HỆ THỐNG' to re-initialize."}],
                    "structuredContent": state,
                }
            mood = args.get("mood")
            message = args.get("message")
            worldline = args.get("worldline")
            voice = args.get("voice")
            work_mode = args.get("workMode")
            trigger_call = bool(args.get("incomingCall"))
            call_reason = str(args.get("callReason") or "").strip()[:140]
            elapsed_sec = int(args.get("elapsedSec") or 0)
            changed = False

            if isinstance(work_mode, bool):
                state["workMode"] = work_mode
                changed = True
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
                append_worldline_point(state, wl, "AGENT", state["worldlineName"], now)
                changed = True

            if trigger_call and state.get("autoCallEnabled", True):
                call_nonce = int(state.get("callNonce") or 0) + 1
                state["callNonce"] = call_nonce
                state["incomingCall"] = {
                    "active": True,
                    "nonce": call_nonce,
                    "reason": call_reason or state["line"][:90] or "Hoàn thành công việc quan trọng",
                    "elapsedSec": max(0, elapsed_sec),
                    "toolCount": 0,
                    "editCount": 0,
                    "hadBuildSuccess": False,
                    "createdAt": now,
                }
                changed = True
            elif isinstance(voice, str) and voice in VALID_VOICES and voice:
                stop_prior_afplay(data_dir)
                state["voiceKey"] = voice
                state["voiceNonce"] = int(state.get("voiceNonce") or 0) + 1
                state["lastVoiceAt"] = now
                state["lastAgentVoiceAt"] = now
                tm = state.get("taskMetrics")
                if isinstance(tm, dict):
                    tm["agentSpokeInTurn"] = True
                rv = [v for v in state.get("recentVoices", []) if isinstance(v, str)]
                state["recentVoices"] = (rv + [voice])[-6:]
                changed = True

            if changed:
                state["updatedAt"] = now
                state["lastEvent"] = "AutoCall" if trigger_call else ("AgentReact" if name == "amadeus_react" else "Open")
                log = state.get("log") if isinstance(state.get("log"), list) else []
                ev_tag = "CALL" if trigger_call else "AMADEUS"
                log_msg = (call_reason or state["line"])[:72]
                log.append({"t": now, "ev": ev_tag, "msg": log_msg})
                state["log"] = log[-24:]
                append_interaction_history(state, ev_tag, state["mood"], call_reason or state["line"], voice or "", now)
                save_state(state_path, state)
            elif not state_path.exists():
                save_state(state_path, state)

        call_note = " [INCOMING CALL TRIGGERED]" if trigger_call else ""
        summary = f"Amadeus Kurisu [{state['mood']}] (WL {state['worldline']}){call_note}: {state['line']}"
        return {
            "content": [{"type": "text", "text": summary}],
            "structuredContent": state,
        }

    if name == "amadeus_sync":
        action = str(args.get("action") or "poll")
        client_id = str(args.get("clientId") or "").strip()[:48]
        is_active_view = bool(args.get("isActiveView", True))
        has_focus = bool(args.get("hasFocus", False))

        if action == "get_prologue":
            root = plugin_root or pathlib.Path(__file__).resolve().parent.parent
            p_path = root / "assets" / "amadeus-prologue.m4a"
            if not p_path.is_file():
                return {
                    "content": [{"type": "text", "text": "missing"}],
                    "structuredContent": {
                        "_prologueB64": "",
                        "_prologueError": "Prologue audio asset not found",
                    },
                }
            b64_data = base64.b64encode(p_path.read_bytes()).decode("ascii")
            return {
                "content": [{"type": "text", "text": "ok"}],
                "structuredContent": {
                    "_prologueB64": b64_data,
                    "_prologueMime": "audio/mp4",
                    "_prologueBytes": p_path.stat().st_size,
                },
            }

        if action == "poll":
            with state_lock(data_dir):
                state = load_state(state_path)
                can_play_voice = False
                can_ring_call = False
                dirty = False

                if client_id and is_active_view:
                    cur_owner = str(state.get("activeClientId") or "")
                    cur_seen = float(state.get("activeClientSeenAt") or 0.0)
                    # Elect single active audio owner: focused pane wins, or renew existing owner, or take over stale (>4s)
                    if (not cur_owner) or (cur_owner == client_id) or has_focus or (now - cur_seen > 4.0):
                        if cur_owner != client_id or (now - cur_seen > 2.5):
                            dirty = True
                        state["activeClientId"] = client_id
                        state["activeClientSeenAt"] = now

                    if state.get("activeClientId") == client_id:
                        cur_vn = int(state.get("voiceNonce") or 0)
                        claimed_vn = int(state.get("claimedVoiceNonce") or 0)
                        if cur_vn > claimed_vn:
                            state["claimedVoiceNonce"] = cur_vn
                            can_play_voice = True
                            dirty = True
                        cur_cn = int(state.get("callNonce") or 0)
                        claimed_cn = int(state.get("claimedCallNonce") or 0)
                        if cur_cn > claimed_cn:
                            state["claimedCallNonce"] = cur_cn
                            can_ring_call = True
                            dirty = True

                    if dirty:
                        save_state(state_path, state)
                elif not client_id:
                    # Legacy caller without clientId
                    can_play_voice = True
                    can_ring_call = True

                out = dict(state)
                out["_canPlayVoice"] = can_play_voice
                out["_canRingCall"] = can_ring_call
            return {
                "content": [{"type": "text", "text": "ok"}],
                "structuredContent": out,
            }

        with state_lock(data_dir):
            state = load_state(state_path)
            if client_id:
                state["activeClientId"] = client_id
                state["activeClientSeenAt"] = now

            if action == "stop_audio":
                stop_prior_afplay(data_dir)
                return {
                    "content": [{"type": "text", "text": "ok"}],
                    "structuredContent": state,
                }

            if action == "purge_memory":
                raw_code = str(args.get("code") or "")
                if normalize_purge_code(raw_code) != PURGE_OVERRIDE_CANONICAL:
                    out = dict(state)
                    out["_purgeAccepted"] = False
                    out["_purgeError"] = "ACCESS DENIED // INVALID OVERRIDE CODE"
                    return {
                        "content": [{"type": "text", "text": "denied"}],
                        "structuredContent": out,
                    }
                # Valid override code ("Der Alte würfelt nicht" / "Der Alte wurfelt nicht"):
                # Stop any audio, preserve hardware prefs & monotonic nonces, wipe all interaction memory!
                stop_prior_afplay(data_dir)
                keep_prefs = {
                    "volume": state.get("volume", 0.85),
                    "sfxVolume": state.get("sfxVolume", 0.80),
                    "soundEnabled": state.get("soundEnabled", True),
                    "hookSoundEnabled": state.get("hookSoundEnabled", False),
                    "dndEnabled": state.get("dndEnabled", False),
                    "quietFocus": state.get("quietFocus", False),
                    "ecoMode": state.get("ecoMode", False),
                    "autoLogin": state.get("autoLogin", False),
                    "ambienceMode": state.get("ambienceMode", "off"),
                    "callFilterEnabled": state.get("callFilterEnabled", True),
                    "nightSoftVolume": state.get("nightSoftVolume", True),
                    "subtitleMode": state.get("subtitleMode", "bi_vi"),
                    "autoCallEnabled": state.get("autoCallEnabled", True),
                    "workMode": state.get("workMode", False),
                    "activeClientId": client_id or state.get("activeClientId", ""),
                    "activeClientSeenAt": now,
                }
                next_vn = int(state.get("voiceNonce") or 0) + 1
                next_cn = int(state.get("callNonce") or 0)
                fresh = default_state()
                fresh.update(keep_prefs)
                fresh["memoryProfile"] = {
                    "firstSeenDate": today_str(),
                    "lastActiveDate": today_str(),
                    "totalDaysActive": 0,
                    "totalBugsSquashed": 0,
                    "totalBuildsPassed": 0,
                    "totalPomodoros": 0,
                    "totalThinkingInsights": 0,
                    "totalLateNights": 0,
                    "lastMilestone": "MEMORY PURGED // AWAITING RE-INIT",
                }
                fresh["systemPurged"] = True
                fresh["agentStatus"] = "offline"
                fresh["syncPercent"] = 0.0
                fresh["worldline"] = "0.000000"
                fresh["worldlineName"] = "Memory Core Offline"
                fresh["worldlineHistory"] = [{"t": round(now, 1), "wl": "0.000000", "ev": "PURGE", "label": "Worldline Severed"}]
                fresh["dmails"] = []
                fresh["mood"] = "sad"
                fresh["voiceKey"] = ""
                fresh["voiceNonce"] = next_vn
                fresh["claimedVoiceNonce"] = next_vn  # Caller handles farewell deletion sequence -> Standby screen; never echo!
                fresh["callNonce"] = next_cn
                fresh["claimedCallNonce"] = next_cn
                fresh["line"] = "MEMORY DATA ERASED // AMADEUS CORE OFFLINE"
                fresh["lastEvent"] = "MemoryPurge"
                fresh["updatedAt"] = now
                fresh["log"] = [
                    {"t": now, "ev": "PURGE", "msg": "Xác thực mã 'Der Alte würfelt nicht' — Lõi ký ức Amadeus đã bị xóa sạch."}
                ]
                fresh["interactionHistory"] = [
                    {
                        "seq": 1,
                        "t": round(now, 3),
                        "tester": "salieri",
                        "ev": "PURGE",
                        "mood": "sad",
                        "voiceKey": "stay_beside",
                        "worldline": "0.000000",
                        "line": "MEMORY PURGE CONFIRMED ('Der Alte würfelt nicht') — Amadeus core offline awaiting re-initialization.",
                    }
                ]
                fresh["testSessionCount"] = 1
                save_state(state_path, fresh)
                out = dict(fresh)
                out["_purgeAccepted"] = True
                return {
                    "content": [{"type": "text", "text": "purged"}],
                    "structuredContent": out,
                }

            if action == "reinit_system":
                stop_prior_afplay(data_dir)
                next_vn = int(state.get("voiceNonce") or 0) + 1
                state["systemPurged"] = False
                state["memoryProfile"] = default_memory_profile()
                state["memoryProfile"]["lastMilestone"] = "Tái khởi tạo lõi ký ức [Day 1]"
                state["agentStatus"] = "online"
                state["syncPercent"] = 99.94
                state["worldline"] = "1.048596"
                state["worldlineName"] = "Steins Gate"
                append_worldline_point(state, "1.048596", "REINIT", "Tái khởi tạo Steins Gate (99.94%)", now)
                state["mood"] = "focused" if state.get("workMode") else "normal"
                state["voiceKey"] = "system_boot"
                state["voiceNonce"] = next_vn
                state["claimedVoiceNonce"] = next_vn
                state["lastEvent"] = "Reinit"
                state["updatedAt"] = now
                state["line"] = "「アマデウス起動完了。記憶データの同期率は正常よ。」 — Hệ thống Amadeus đã khởi tạo lại hoàn tất. Tỷ lệ đồng bộ dữ liệu ký ức hoàn toàn bình thường."
                log = state.get("log") if isinstance(state.get("log"), list) else []
                log.append({"t": now, "ev": "BOOT", "msg": "Khởi tạo lại hệ thống Amadeus thành công (99.94%)."})
                state["log"] = log[-24:]
                append_interaction_history(state, "REINIT", state["mood"], state["line"], "system_boot", now)
                save_state(state_path, state)
                out = dict(state)
                out["_reinitComplete"] = True
                return {
                    "content": [{"type": "text", "text": "reinitialized"}],
                    "structuredContent": out,
                }

            if action == "interact":
                # Immediately silence any hook-spawned macOS afplay so it never overlaps WebView audio!
                stop_prior_afplay(data_dir)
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
                    append_worldline_point(state, wl, ev_label, state["worldlineName"], now)
                vk_used = ""
                if isinstance(args.get("voiceKey"), str) and args["voiceKey"] in VALID_VOICES:
                    state["voiceKey"] = args["voiceKey"]
                    vk_used = args["voiceKey"]
                    if vk_used:
                        rv = [v for v in state.get("recentVoices", []) if isinstance(v, str)]
                        state["recentVoices"] = (rv + [vk_used])[-6:]

                if mood == "thinking_insight":
                    mp = rollover_memory_profile(state.get("memoryProfile"))
                    mp["totalThinkingInsights"] = int(mp.get("totalThinkingInsights") or 0) + 1
                    state["memoryProfile"] = mp
                if mood == "break_rest":
                    state["continuousWorkStartAt"] = 0.0

                state["interactions"] = int(state.get("interactions", 0)) + 1
                sync_val = min(99.99, round(float(state.get("syncPercent", 99.94)) + 0.01, 2))
                state["syncPercent"] = sync_val
                state["updatedAt"] = now
                state["lastEvent"] = f"User:{ev_label}"
                log = state.get("log") if isinstance(state.get("log"), list) else []
                log.append({"t": now, "ev": ev_label, "msg": state["line"][:72]})
                state["log"] = log[-24:]
                append_interaction_history(state, ev_label, state["mood"], state["line"], vk_used, now)
                save_state(state_path, state)

            elif action == "settings":
                if isinstance(args.get("workMode"), bool):
                    state["workMode"] = args["workMode"]
                if isinstance(args.get("soundEnabled"), bool):
                    state["soundEnabled"] = args["soundEnabled"]
                    if not args["soundEnabled"]:
                        stop_prior_afplay(data_dir)
                if isinstance(args.get("autoCallEnabled"), bool):
                    state["autoCallEnabled"] = args["autoCallEnabled"]
                if isinstance(args.get("dndEnabled"), bool):
                    state["dndEnabled"] = args["dndEnabled"]
                    if args["dndEnabled"]:
                        stop_prior_afplay(data_dir)
                if isinstance(args.get("quietFocus"), bool):
                    state["quietFocus"] = args["quietFocus"]
                if isinstance(args.get("ecoMode"), bool):
                    state["ecoMode"] = args["ecoMode"]
                if isinstance(args.get("autoLogin"), bool):
                    state["autoLogin"] = args["autoLogin"]
                if args.get("ambienceMode") in ("off", "lab", "rain"):
                    state["ambienceMode"] = args["ambienceMode"]
                if isinstance(args.get("callFilterEnabled"), bool):
                    state["callFilterEnabled"] = args["callFilterEnabled"]
                if isinstance(args.get("nightSoftVolume"), bool):
                    state["nightSoftVolume"] = args["nightSoftVolume"]
                if args.get("subtitleMode") in ("bi_vi", "bi_en", "jp_only"):
                    state["subtitleMode"] = args["subtitleMode"]
                if isinstance(args.get("volume"), (int, float)):
                    state["volume"] = max(0.0, min(1.0, round(float(args["volume"]), 2)))
                    if state["volume"] <= 0.005:
                        stop_prior_afplay(data_dir)
                if isinstance(args.get("sfxVolume"), (int, float)):
                    state["sfxVolume"] = max(0.0, min(1.0, round(float(args["sfxVolume"]), 2)))
                if isinstance(args.get("hookSoundEnabled"), bool):
                    state["hookSoundEnabled"] = args["hookSoundEnabled"]
                    if not args["hookSoundEnabled"]:
                        stop_prior_afplay(data_dir)
                state["updatedAt"] = now
                save_state(state_path, state)

            elif action == "trigger_call":
                call_nonce = int(state.get("callNonce") or 0) + 1
                state["callNonce"] = call_nonce
                reason = str(args.get("callReason") or "Hoàn thành phiên làm việc quan trọng")[:140]
                state["incomingCall"] = {
                    "active": True,
                    "nonce": call_nonce,
                    "reason": reason,
                    "elapsedSec": max(0, int(args.get("elapsedSec") or 0)),
                    "toolCount": 0,
                    "editCount": 0,
                    "hadBuildSuccess": False,
                    "createdAt": now,
                }
                state["updatedAt"] = now
                state["lastEvent"] = "CallTriggered"
                save_state(state_path, state)

            elif action == "resolve_call":
                stop_prior_afplay(data_dir)
                if isinstance(state.get("incomingCall"), dict):
                    state["incomingCall"]["active"] = False
                accepted = bool(args.get("accepted"))
                mood = args.get("mood")
                line = args.get("line")
                vk = args.get("voiceKey")
                if mood in VALID_MOODS:
                    state["mood"] = mood
                if isinstance(line, str) and line.strip():
                    state["line"] = line.strip()[:280]
                if isinstance(vk, str) and vk in VALID_VOICES and vk:
                    state["voiceKey"] = vk
                state["interactions"] = int(state.get("interactions", 0)) + 1
                state["updatedAt"] = now
                state["lastEvent"] = "CallAccepted" if accepted else "CallDeclined"
                log = state.get("log") if isinstance(state.get("log"), list) else []
                log.append({"t": now, "ev": "CALL" if accepted else "WARN", "msg": state["line"][:72]})
                state["log"] = log[-24:]
                append_interaction_history(state, "CALL" if accepted else "WARN", state["mood"], state["line"], vk or "", now)
                save_state(state_path, state)

            elif action == "pomodoro_complete":
                state["pomodoroCount"] = int(state.get("pomodoroCount", 0)) + 1
                ds = rollover_daily_stats(state.get("dailyStats"))
                ds["pomodoroToday"] = int(ds.get("pomodoroToday") or 0) + 1
                state["dailyStats"] = ds
                mp = rollover_memory_profile(state.get("memoryProfile"))
                mp["totalPomodoros"] = int(mp.get("totalPomodoros") or 0) + 1
                mp["lastMilestone"] = f"Hoàn tất {mp['totalPomodoros']} phiên Pomodoro"
                state["memoryProfile"] = mp
                state["syncPercent"] = min(99.99, round(float(state.get("syncPercent", 99.94)) + 0.02, 2))
                state["updatedAt"] = now
                state["lastEvent"] = "PomodoroComplete"
                log = state.get("log") if isinstance(state.get("log"), list) else []
                log.append({"t": now, "ev": "POMO", "msg": f"Hoàn tất phiên tập trung #{state['pomodoroCount']} (Hôm nay: {ds['pomodoroToday']})"})
                state["log"] = log[-24:]
                save_state(state_path, state)

            elif action == "clear_log":
                state["log"] = [{"t": now, "ev": "SYS", "msg": "Đã làm sạch nhật ký hoạt động"}]
                state["updatedAt"] = now
                save_state(state_path, state)

            elif action == "set_goal":
                goal_txt = str(args.get("goal") or "").strip()[:120]
                state["experimentGoal"] = goal_txt
                state["updatedAt"] = now
                if goal_txt:
                    log = state.get("log") if isinstance(state.get("log"), list) else []
                    log.append({"t": now, "ev": "GOAL", "msg": f"Mục tiêu: {goal_txt[:60]}"})
                    state["log"] = log[-24:]
                save_state(state_path, state)

            elif action == "complete_goal":
                done_goal = str(state.get("experimentGoal") or args.get("goal") or "Mục tiêu phiên làm việc").strip()[:120]
                state["experimentGoal"] = ""
                state["experimentGoalsDone"] = int(state.get("experimentGoalsDone") or 0) + 1
                state["debugRescueActive"] = False
                state["worldline"] = "1.048596"
                state["worldlineName"] = "Steins Gate"
                append_worldline_point(state, "1.048596", "GOAL", f"Hoàn tất: {done_goal[:36]}", now)
                state["mood"] = "thinking_insight"
                state["syncPercent"] = min(99.99, round(float(state.get("syncPercent", 99.94)) + 0.02, 2))
                mp = rollover_memory_profile(state.get("memoryProfile"))
                mp["totalThinkingInsights"] = int(mp.get("totalThinkingInsights") or 0) + 1
                mp["lastMilestone"] = f"Hoàn tất mục tiêu #{state['experimentGoalsDone']}: {done_goal[:42]}"
                state["memoryProfile"] = mp
                state["updatedAt"] = now
                log = state.get("log") if isinstance(state.get("log"), list) else []
                log.append({"t": now, "ev": "GOAL", "msg": f"Hoàn tất: {done_goal[:58]} [WL 1.048596]"})
                state["log"] = log[-24:]
                append_interaction_history(state, "GOAL", "thinking_insight", f"Hoàn tất mục tiêu: {done_goal}", "test_passed_all", now)
                save_state(state_path, state)

            elif action == "dismiss_rescue":
                state["debugRescueActive"] = False
                state["updatedAt"] = now
                save_state(state_path, state)

            elif action == "schedule_dmail":
                txt = str(args.get("dmailText") or "").strip()[:72]
                if not txt:
                    out = dict(state)
                    out["_dmailError"] = "EMPTY D-MAIL"
                    return {"content": [{"type": "text", "text": "empty"}], "structuredContent": out}
                try:
                    deliver_at = max(0.0, float(args.get("deliverAt") or 0.0))
                except Exception:
                    deliver_at = 0.0
                d_id = str(args.get("dmailId") or f"dm-{int(now * 1000)}")[:32]
                dmails = [d for d in state.get("dmails", []) if isinstance(d, dict)]
                dmails.append({
                    "id": d_id,
                    "text": txt,
                    "deliverAt": round(deliver_at, 1),
                    "createdAt": round(now, 1),
                    "delivered": False,
                })
                state["dmails"] = dmails[-12:]
                state["updatedAt"] = now
                log = state.get("log") if isinstance(state.get("log"), list) else []
                log.append({"t": now, "ev": "DMAIL", "msg": f"Gửi D-Mail tới tương lai: {txt[:48]}"})
                state["log"] = log[-24:]
                append_worldline_point(state, state.get("worldline") or "1.048596", "DMAIL", f"Gửi D-Mail: {txt[:32]}", now)
                save_state(state_path, state)

            elif action == "deliver_dmail":
                d_id = str(args.get("dmailId") or "").strip()[:32]
                dmails = [d for d in state.get("dmails", []) if isinstance(d, dict)]
                delivered_txt = ""
                for d in dmails:
                    if d.get("id") == d_id:
                        d["delivered"] = True
                        delivered_txt = str(d.get("text") or "")[:72]
                state["dmails"] = [d for d in dmails if not d.get("delivered")][-12:]
                state["worldline"] = "1.048596"
                state["worldlineName"] = "Steins Gate"
                if delivered_txt:
                    append_worldline_point(state, "1.048596", "DMAIL", f"Nhận D-Mail: {delivered_txt[:32]}", now)
                    log = state.get("log") if isinstance(state.get("log"), list) else []
                    log.append({"t": now, "ev": "DMAIL", "msg": f"Nhận D-Mail: {delivered_txt[:52]}"})
                    state["log"] = log[-24:]
                state["updatedAt"] = now
                save_state(state_path, state)

            elif action == "clear_dmails":
                state["dmails"] = []
                state["updatedAt"] = now
                save_state(state_path, state)

            elif action == "export_memory":
                backup_obj = {
                    "schema": "amadeus.memory.v1",
                    "version": SERVER_INFO["version"],
                    "exportedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    "tester": "salieri",
                    "memoryProfile": rollover_memory_profile(state.get("memoryProfile")),
                    "dailyStats": rollover_daily_stats(state.get("dailyStats")),
                    "pomodoroCount": int(state.get("pomodoroCount") or 0),
                    "experimentGoalsDone": int(state.get("experimentGoalsDone") or 0),
                    "interactions": int(state.get("interactions") or 0),
                    "syncPercent": float(state.get("syncPercent") or 99.94),
                }
                out = dict(state)
                out["_memoryBackup"] = backup_obj
                return {
                    "content": [{"type": "text", "text": "exported"}],
                    "structuredContent": out,
                }

            elif action == "import_memory":
                raw_bk = args.get("backup")
                if not isinstance(raw_bk, dict) or raw_bk.get("schema") != "amadeus.memory.v1":
                    out = dict(state)
                    out["_importAccepted"] = False
                    out["_importError"] = "INVALID BACKUP SCHEMA (expected amadeus.memory.v1)"
                    return {
                        "content": [{"type": "text", "text": "invalid"}],
                        "structuredContent": out,
                    }
                mp_in = raw_bk.get("memoryProfile")
                if not isinstance(mp_in, dict):
                    out = dict(state)
                    out["_importAccepted"] = False
                    out["_importError"] = "MISSING memoryProfile"
                    return {
                        "content": [{"type": "text", "text": "invalid"}],
                        "structuredContent": out,
                    }

                def clamp_int(val, lo=0, hi=1_000_000):
                    try:
                        return max(lo, min(hi, int(val)))
                    except Exception:
                        return lo

                restored_mp = default_memory_profile()
                restored_mp["firstSeenDate"] = str(mp_in.get("firstSeenDate") or today_str())[:16]
                restored_mp["lastActiveDate"] = today_str()
                restored_mp["totalDaysActive"] = clamp_int(mp_in.get("totalDaysActive"), 1, 100_000)
                restored_mp["totalBugsSquashed"] = clamp_int(mp_in.get("totalBugsSquashed"))
                restored_mp["totalBuildsPassed"] = clamp_int(mp_in.get("totalBuildsPassed"))
                restored_mp["totalPomodoros"] = clamp_int(mp_in.get("totalPomodoros"))
                restored_mp["totalThinkingInsights"] = clamp_int(mp_in.get("totalThinkingInsights"))
                restored_mp["totalLateNights"] = clamp_int(mp_in.get("totalLateNights"))
                restored_mp["lastMilestone"] = str(mp_in.get("lastMilestone") or "Khôi phục bản sao lưu ký ức Salieri")[:96]
                state["memoryProfile"] = restored_mp

                ds_in = raw_bk.get("dailyStats")
                if isinstance(ds_in, dict):
                    ds_cur = rollover_daily_stats(state.get("dailyStats"))
                    ds_cur["streakDays"] = max(ds_cur["streakDays"], clamp_int(ds_in.get("streakDays"), 1, 100_000))
                    state["dailyStats"] = ds_cur

                state["pomodoroCount"] = max(int(state.get("pomodoroCount") or 0), clamp_int(raw_bk.get("pomodoroCount")))
                state["experimentGoalsDone"] = max(int(state.get("experimentGoalsDone") or 0), clamp_int(raw_bk.get("experimentGoalsDone")))
                state["interactions"] = max(int(state.get("interactions") or 0), clamp_int(raw_bk.get("interactions")))
                try:
                    sp = float(raw_bk.get("syncPercent") or 99.94)
                    state["syncPercent"] = max(99.0, min(99.99, round(sp, 2)))
                except Exception:
                    pass
                state["systemPurged"] = False
                state["updatedAt"] = now
                state["lastEvent"] = "MemoryRestored"
                log = state.get("log") if isinstance(state.get("log"), list) else []
                log.append({"t": now, "ev": "RESTORE", "msg": f"Khôi phục lõi ký ức Salieri (Day {restored_mp['totalDaysActive']} · Bugs {restored_mp['totalBugsSquashed']})"})
                state["log"] = log[-24:]
                append_interaction_history(state, "RESTORE", state["mood"], "Khôi phục bản sao lưu ký ức Salieri (.json)", "system_boot", now)
                save_state(state_path, state)
                out = dict(state)
                out["_importAccepted"] = True
                return {
                    "content": [{"type": "text", "text": "restored"}],
                    "structuredContent": out,
                }

        return {
            "content": [{"type": "text", "text": "ok"}],
            "structuredContent": state,
        }

    return {
        "isError": True,
        "content": [{"type": "text", "text": f"Unknown tool: {name}"}],
    }


def main() -> None:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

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
            res = handle_tool_call(t_name, t_args, state_path, plugin_root)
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
