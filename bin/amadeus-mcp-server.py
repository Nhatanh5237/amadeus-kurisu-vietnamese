#!/usr/bin/env python3
"""Zero-dependency Python 3 MCP Server for the Amadeus Kurisu Interactive MCP App (v7.4.0)."""

from __future__ import annotations

import argparse
import base64
from contextlib import contextmanager
import datetime
import hashlib
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import urllib.error
import urllib.request

_STDOUT_LOCK = threading.Lock()
_INPROC_LOCK = threading.Lock()
_TTS_SEQ_LOCK = threading.Lock()
_TTS_SEQ = 0
_BG_TTS_THREADS: list[threading.Thread] = []

try:
    import fcntl
except ImportError:  # Windows fallback
    fcntl = None

try:
    import msvcrt
except ImportError:
    msvcrt = None

APP_URI = "ui://amadeus/app.html"
SERVER_INFO = {"name": "amadeus", "version": "7.4.0"}
VALID_TTS_SPEAKERS = ("kurisu", "amadeus", "phone")
VALID_TTS_LANGUAGES = ("Japanese", "English", "Vietnamese", "Auto")
DEFAULT_TTS_URL = os.environ.get("AMADEUS_TTS_URL", "http://127.0.0.1:8765/tts")
TTS_TIMEOUT_SEC = float(os.environ.get("AMADEUS_TTS_TIMEOUT", "90"))
TTS_AUTOSTART = os.environ.get("AMADEUS_TTS_AUTOSTART", "1").strip().lower() not in ("0", "false", "no")
TTS_MAX_RAW_BYTES = 700 * 1024
TTS_CACHE_LIMIT = 32
_AUDIO_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{8,40}$")
_TTS_BOOT_LOCK = threading.Lock()
_PLUGIN_ROOT_ACTIVE: pathlib.Path | None = None
_GAME_GUARD_FN = None
_GAME_GUARD_LOADED = False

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
    """Cross-process + in-process exclusive lock shared with hooks/amadeus-hook.py."""
    data_dir.mkdir(parents=True, exist_ok=True)
    lock_path = data_dir / "amadeus_hook.lock"
    with _INPROC_LOCK:
        if fcntl is not None:
            with open(lock_path, "w", encoding="utf-8") as fh:
                fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
                try:
                    yield
                finally:
                    fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            return
        if msvcrt is not None:
            with open(lock_path, "a+b") as fh:
                fh.seek(0, os.SEEK_END)
                if fh.tell() == 0:
                    fh.write(b"0")
                    fh.flush()
                locked = False
                deadline = time.monotonic() + 2.0
                while time.monotonic() < deadline:
                    try:
                        fh.seek(0)
                        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                        locked = True
                        break
                    except OSError:
                        time.sleep(0.01)
                try:
                    yield
                finally:
                    if locked:
                        try:
                            fh.seek(0)
                            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                        except OSError:
                            pass
            return
        yield


def _tts_base_and_port(tts_url: str) -> tuple[str, int] | None:
    """Return (base_url, port) only when tts_url targets local loopback."""
    if not any(h in tts_url for h in ("127.0.0.1", "localhost", "[::1]")):
        return None
    try:
        import urllib.parse
        parsed = urllib.parse.urlparse(tts_url)
        port = parsed.port or 8765
        host = parsed.hostname or "127.0.0.1"
        return f"http://{host}:{port}", port
    except Exception:
        return "http://127.0.0.1:8765", 8765


def _tts_is_healthy(base_url: str, timeout: float = 0.6) -> bool:
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"{base_url}/health", timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def _detect_running_game(plugin_root: pathlib.Path | None = None) -> str | None:
    """Fast (<2ms) zero-dependency Windows heavy-game check via tts_service/game_guard.py."""
    global _GAME_GUARD_FN, _GAME_GUARD_LOADED
    if not _GAME_GUARD_LOADED:
        _GAME_GUARD_LOADED = True
        root = plugin_root or _PLUGIN_ROOT_ACTIVE
        if root is not None:
            guard_py = root / "tts_service" / "game_guard.py"
            if guard_py.is_file():
                try:
                    import importlib.util
                    spec = importlib.util.spec_from_file_location("_amadeus_game_guard", str(guard_py))
                    if spec and spec.loader:
                        mod = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(mod)
                        _GAME_GUARD_FN = getattr(mod, "detect_running_game", None)
                except Exception:
                    _GAME_GUARD_FN = None
    if callable(_GAME_GUARD_FN):
        try:
            return _GAME_GUARD_FN()
        except Exception:
            return None
    return None


def stop_tts_service(data_dir: pathlib.Path, tts_url: str = DEFAULT_TTS_URL, reason: str = "manual") -> bool:
    """Cleanly stop the local TTS microservice to release 100% of GPU VRAM and RAM."""
    info = _tts_base_and_port(tts_url)
    stopped = False
    if info is not None:
        base_url, _ = info
        try:
            payload = json.dumps({"reason": reason}).encode("utf-8")
            req = urllib.request.Request(
                f"{base_url}/shutdown",
                data=payload,
                headers={"Content-Type": "application/json", "User-Agent": "Amadeus-MCP/7.0"},
                method="POST",
            )
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(req, timeout=1.8) as resp:
                if resp.status == 200:
                    stopped = True
        except Exception:
            pass

        # Wait briefly for graceful VRAM unload & exit
        if stopped:
            deadline = time.monotonic() + 2.5
            while time.monotonic() < deadline:
                if not _tts_is_healthy(base_url, timeout=0.3):
                    break
                time.sleep(0.15)

    # Fallback: terminate recorded PID if local server is still alive (e.g., legacy instance without /shutdown)
    pid_file = data_dir / "amadeus_tts.pid"
    if pid_file.is_file():
        still_up = bool(info is not None and _tts_is_healthy(info[0], timeout=0.35))
        try:
            old_pid = int(pid_file.read_text(encoding="utf-8").strip())
        except Exception:
            old_pid = 0
        if still_up and old_pid > 1:
            try:
                if sys.platform == "win32":
                    subprocess.run(
                        ["taskkill", "/PID", str(old_pid), "/F"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=3.0,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
                    )
                else:
                    os.kill(old_pid, signal.SIGTERM)
                stopped = True
            except Exception:
                pass
        if not (info is not None and _tts_is_healthy(info[0], timeout=0.3)):
            try:
                pid_file.unlink(missing_ok=True)
            except OSError:
                pass
    return stopped


def ensure_tts_service_running(plugin_root: pathlib.Path | None, data_dir: pathlib.Path, tts_url: str = DEFAULT_TTS_URL) -> bool:
    """Silently auto-start bundled tts_service/server.py in the background on Windows/macOS/Linux if not running."""
    if not TTS_AUTOSTART or plugin_root is None:
        return False
    running_game = _detect_running_game(plugin_root)
    if running_game:
        # Never spin up GPU TTS while a heavy game is active; stop existing instance if still resident
        if _tts_base_and_port(tts_url) and _tts_is_healthy(_tts_base_and_port(tts_url)[0], timeout=0.3):
            stop_tts_service(data_dir, tts_url, reason=f"game:{running_game}")
        return False
    info = _tts_base_and_port(tts_url)
    if info is None:
        return False
    base_url, port = info
    if _tts_is_healthy(base_url, timeout=0.4):
        return True
    server_py = plugin_root / "tts_service" / "server.py"
    if not server_py.is_file():
        return False

    with _TTS_BOOT_LOCK:
        if _tts_is_healthy(base_url, timeout=0.4):
            return True

        # Auto-detect dedicated Local Qwen3-TTS Conda environment on E:\amadeus-tts if installed
        local_py = pathlib.Path(os.environ.get("AMADEUS_TTS_PYTHON", r"E:\amadeus-tts\env\python.exe"))
        local_model = pathlib.Path(os.environ.get("AMADEUS_TTS_MODEL_DIR", r"E:\amadeus-tts\model"))
        explicit_backend = os.environ.get("TTS_BACKEND", "").strip()
        use_local_env = (
            (explicit_backend == "local" or not explicit_backend)
            and local_py.is_file()
            and local_model.is_dir()
        )
        backend = explicit_backend or ("local" if use_local_env else "hf_space")
        py_exec = str(local_py) if use_local_env else sys.executable
        cache_dir = data_dir / "tts_service_cache"
        pid_file = data_dir / "amadeus_tts.pid"
        cmd = [
            py_exec, "-X", "utf8", str(server_py),
            "--backend", backend,
            "--port", str(port),
            "--cache-dir", str(cache_dir),
            "--pid-file", str(pid_file),
        ]
        child_env = os.environ.copy()
        if use_local_env:
            tts_base = local_py.parent.parent
            child_env.setdefault("TTS_MODEL_ID", str(local_model))
            child_env.setdefault("HF_HOME", str(tts_base / "hf_cache"))
            child_env.setdefault("TORCH_HOME", str(tts_base / "torch_cache"))
            child_env.setdefault("XDG_CACHE_HOME", str(tts_base / "cache"))
            child_env.setdefault("TMP", str(tts_base / "tmp"))
            child_env.setdefault("TEMP", str(tts_base / "tmp"))
            vi_lora = tts_base / "vi_lora" / "adapter"
            if (vi_lora / "adapter_model.safetensors").is_file():
                child_env.setdefault("TTS_VI_LORA_DIR", str(vi_lora))
            child_env["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
        popen_kwargs: dict = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "cwd": str(server_py.parent),
            "env": child_env,
        }
        if sys.platform == "win32":
            popen_kwargs["creationflags"] = (
                getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
            )
        else:
            popen_kwargs["start_new_session"] = True
        try:
            proc = subprocess.Popen(cmd, **popen_kwargs)
            try:
                data_dir.mkdir(parents=True, exist_ok=True)
                (data_dir / "amadeus_tts.pid").write_text(str(proc.pid), encoding="utf-8")
            except OSError:
                pass
        except Exception:
            return False

        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline:
            if _tts_is_healthy(base_url, timeout=0.4):
                return True
            time.sleep(0.15)
        return False


def lookup_cached_tts(
    data_dir: pathlib.Path,
    jp_text: str,
    speaker: str = "kurisu",
    language: str = "Japanese",
) -> tuple[str, str] | None:
    """Instant (<1ms) disk-cache lookup in PLUGIN_DATA/tts_cache."""
    text = str(jp_text or "").strip()[:200]
    if not text:
        return None
    spk = str(speaker or "kurisu").strip().lower()
    if spk not in VALID_TTS_SPEAKERS:
        spk = "kurisu"
    cache_dir = data_dir / "tts_cache"
    audio_id = hashlib.sha256(f"{spk}|{language}|{text}".encode("utf-8")).hexdigest()[:24]
    for ext, mime in ((".wav", "audio/wav"), (".mp3", "audio/mpeg"), (".ogg", "audio/ogg")):
        p = cache_dir / f"{audio_id}{ext}"
        if p.is_file() and 0 < p.stat().st_size <= TTS_MAX_RAW_BYTES:
            try:
                os.utime(p, None)
            except OSError:
                pass
            return audio_id, mime
    return None


def synthesize_dynamic_tts(
    data_dir: pathlib.Path,
    jp_text: str,
    speaker: str = "kurisu",
    language: str = "Japanese",
    tts_url: str = DEFAULT_TTS_URL,
) -> tuple[str, str] | None:
    """Request dynamic Kurisu TTS from local microservice; returns (audio_id, mime) or None on fallback."""
    text = str(jp_text or "").strip()[:200]
    if not text:
        return None
    spk = str(speaker or "kurisu").strip().lower()
    if spk not in VALID_TTS_SPEAKERS:
        spk = "kurisu"
    cache_dir = data_dir / "tts_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    audio_id = hashlib.sha256(f"{spk}|{language}|{text}".encode("utf-8")).hexdigest()[:24]

    # Fast hit from PLUGIN_DATA/tts_cache
    for ext, mime in ((".wav", "audio/wav"), (".mp3", "audio/mpeg"), (".ogg", "audio/ogg")):
        p = cache_dir / f"{audio_id}{ext}"
        if p.is_file() and 0 < p.stat().st_size <= TTS_MAX_RAW_BYTES:
            try:
                os.utime(p, None)
            except OSError:
                pass
            return audio_id, mime

    try:
        payload = json.dumps({"text": text, "speaker": spk, "language": language}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            tts_url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "Amadeus-MCP/7.0"},
            method="POST",
        )
        opener = (
            urllib.request.build_opener(urllib.request.ProxyHandler({}))
            if any(h in tts_url for h in ("127.0.0.1", "localhost", "[::1]"))
            else urllib.request.build_opener()
        )
        with opener.open(req, timeout=TTS_TIMEOUT_SEC) as resp:
            if resp.status != 200:
                return None
            raw = resp.read()
            mime = (resp.headers.get("Content-Type") or "audio/wav").split(";")[0].strip().lower()
            if raw.startswith(b"RIFF"):
                mime = "audio/wav"
            elif raw.startswith(b"OggS"):
                mime = "audio/ogg"
            elif raw.startswith(b"ID3") or raw[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
                mime = "audio/mpeg"
            elif not mime.startswith("audio/"):
                mime = "audio/wav"
    except Exception:
        return None

    if not raw or len(raw) > TTS_MAX_RAW_BYTES:
        return None

    ext = ".mp3" if "mpeg" in mime else (".ogg" if "ogg" in mime else ".wav")
    target = cache_dir / f"{audio_id}{ext}"
    tmp = cache_dir / f".{audio_id}.tmp"
    try:
        tmp.write_bytes(raw)
        os.replace(tmp, target)
    except OSError:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        return None

    # Evict oldest cached files beyond TTS_CACHE_LIMIT
    try:
        files = [f for f in cache_dir.iterdir() if f.is_file() and not f.name.startswith(".")]
        if len(files) > TTS_CACHE_LIMIT:
            files.sort(key=lambda f: f.stat().st_mtime)
            for old in files[: len(files) - TTS_CACHE_LIMIT]:
                old.unlink(missing_ok=True)
    except OSError:
        pass
    return audio_id, mime


def load_tts_audio_b64(data_dir: pathlib.Path, audio_id: str) -> tuple[str, str] | None:
    aid = str(audio_id or "").strip()
    if not _AUDIO_ID_RE.match(aid):
        return None
    cache_dir = data_dir / "tts_cache"
    for ext, mime in ((".wav", "audio/wav"), (".mp3", "audio/mpeg"), (".ogg", "audio/ogg")):
        p = cache_dir / f"{aid}{ext}"
        if p.is_file() and 0 < p.stat().st_size <= TTS_MAX_RAW_BYTES:
            try:
                return mime, base64.b64encode(p.read_bytes()).decode("ascii")
            except OSError:
                return None
    return None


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


INCOMING_CALL_TTL_SEC = 90.0


def is_active_incoming_call(state: dict, now: float, ttl_sec: float = INCOMING_CALL_TTL_SEC) -> bool:
    """Return True only for a fresh active incoming call; auto-expire stale calls left behind when the pane was closed."""
    inc = state.get("incomingCall")
    if not isinstance(inc, dict) or not inc.get("active"):
        return False
    created_at = float(inc.get("createdAt") or 0.0)
    if created_at <= 0.0 or (now - created_at) >= ttl_sec:
        inc["active"] = False
        return False
    return True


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
        "gameMode": False,
        "ttsEnabled": True,
        "ttsSpeaker": "kurisu",
        "ttsLanguage": "Japanese",
        "ttsAudioId": "",
        "ttsMime": "",
        "ttsText": "",
        "ttsPendingUntil": 0.0,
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
    st["gameMode"] = bool(st.get("gameMode", False))
    st["ttsEnabled"] = bool(st.get("ttsEnabled", True))
    if str(st.get("ttsSpeaker") or "").lower() not in VALID_TTS_SPEAKERS:
        st["ttsSpeaker"] = "kurisu"
    if str(st.get("ttsLanguage") or "") not in VALID_TTS_LANGUAGES:
        st["ttsLanguage"] = "Japanese"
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
    line = json.dumps(obj, ensure_ascii=False) + "\n"
    with _STDOUT_LOCK:
        sys.stdout.write(line)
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
                        "description": "Optional Japanese voice clip (56 unique clips) to queue (also used as fallback when dynamic TTS is offline).",
                    },
                    "jpText": {
                        "type": "string",
                        "description": "Optional short Japanese sentence (<= 90 chars) for live Makise Kurisu Qwen3-TTS synthesis.",
                    },
                    "enText": {
                        "type": "string",
                        "description": "Optional short English sentence (<= 160 chars) for live Makise Kurisu Qwen3-TTS synthesis when English voice mode is active.",
                    },
                    "viText": {
                        "type": "string",
                        "description": "Optional short Vietnamese sentence (<= 180 chars) for live unified Qwen3-TTS Makise Kurisu (+ Vietnamese LoRA merge) synthesis when Vietnamese voice mode is active.",
                    },
                    "ttsText": {
                        "type": "string",
                        "description": "Optional explicit TTS text override (used with ttsLanguage).",
                    },
                    "ttsLanguage": {
                        "type": "string",
                        "enum": list(VALID_TTS_LANGUAGES),
                        "description": "Optional TTS language override: Japanese, English, Vietnamese, or Auto.",
                    },
                    "speaker": {
                        "type": "string",
                        "enum": list(VALID_TTS_SPEAKERS),
                        "description": "Optional Qwen3-TTS voice profile override: kurisu, amadeus, or phone.",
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
                        "description": "Optional unique Japanese voice clip (56 total) to play alongside Kurisu's reaction (also used as automatic fallback when dynamic TTS is offline).",
                    },
                    "jpText": {
                        "type": "string",
                        "description": "Optional short Japanese sentence (<= 90 chars) for live Makise Kurisu Qwen3-TTS synthesis. Automatically falls back to 'voice' if TTS service is unavailable.",
                    },
                    "enText": {
                        "type": "string",
                        "description": "Optional short English sentence (<= 160 chars) for live Makise Kurisu Qwen3-TTS synthesis when English voice mode is active.",
                    },
                    "viText": {
                        "type": "string",
                        "description": "Optional short Vietnamese sentence (<= 180 chars) for live unified Qwen3-TTS Makise Kurisu (+ Vietnamese LoRA merge) synthesis when Vietnamese voice mode is active.",
                    },
                    "ttsText": {
                        "type": "string",
                        "description": "Optional explicit TTS text override (used with ttsLanguage).",
                    },
                    "ttsLanguage": {
                        "type": "string",
                        "enum": list(VALID_TTS_LANGUAGES),
                        "description": "Optional TTS language override: Japanese, English, Vietnamese, or Auto (defaults to the user's selected UI language).",
                    },
                    "speaker": {
                        "type": "string",
                        "enum": list(VALID_TTS_SPEAKERS),
                        "description": "Optional Qwen3-TTS voice profile override: kurisu, amadeus, or phone (auto-uses 'phone' when incomingCall is true).",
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
                            "dismiss_rescue", "get_prologue", "get_tts_audio", "unload_vram",
                            "export_memory", "import_memory",
                            "schedule_dmail", "deliver_dmail", "clear_dmails",
                        ],
                    },
                    "ttsAudioId": {"type": "string"},
                    "ttsEnabled": {"type": "boolean"},
                    "gameMode": {"type": "boolean"},
                    "ttsSpeaker": {"type": "string"},
                    "ttsLanguage": {"type": "string"},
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
        {
            "name": "amadeus_check_update",
            "title": "Check Amadeus GitHub Updates",
            "description": "Fast zero-shell check comparing installed Amadeus version and local main commit against upstream GitHub releases/main (~0.5-1.5s, uses 5m cache unless force=true).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "force": {
                        "type": "boolean",
                        "description": "Set true to bypass the 5-minute cache and query GitHub API directly.",
                    },
                },
                "additionalProperties": False,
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

    if name == "amadeus_check_update":
        force_chk = bool(args.get("force", False))
        root = plugin_root or pathlib.Path(__file__).resolve().parent.parent
        local_ver = SERVER_INFO.get("version", "")
        try:
            pj = json.loads((root / "plugin.json").read_text(encoding="utf-8"))
            if pj.get("version"):
                local_ver = str(pj["version"]).strip()
        except Exception:
            pass
        cur_st = load_state(state_path)
        last_chk = float(cur_st.get("lastUpdateCheckAt") or 0.0)
        cached_tag = str(cur_st.get("latestUpstreamVersion") or "")
        cached_sha = str(cur_st.get("latestUpstreamSha") or "")
        if (not force_chk) and last_chk > 0 and (now - last_chk) < 300.0 and (cached_tag or cached_sha):
            res = {
                "ok": True,
                "cached": True,
                "localVer": local_ver,
                "remoteTag": cached_tag,
                "remoteSha": cached_sha,
                "hasUpdate": bool(cached_tag and cached_tag.lstrip("v") != local_ver.lstrip("v")),
            }
        else:
            hook_py = root / "hooks" / "amadeus-hook.py"
            res = {"ok": False, "error": "hook module missing"}
            if hook_py.is_file():
                try:
                    import importlib.util
                    spec = importlib.util.spec_from_file_location("_amadeus_hook_upd", str(hook_py))
                    if spec and spec.loader:
                        mod = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(mod)
                        res = mod.run_github_update_check(str(root), data_dir, force=False)
                        res["cached"] = False
                except Exception as exc:
                    res = {"ok": False, "error": str(exc)}
        up_to_date = bool(res.get("ok")) and not bool(res.get("hasUpdate"))
        res["upToDate"] = up_to_date
        if not res.get("ok"):
            txt = f"Update check failed: {res.get('error') or res.get('reason') or 'unreachable'}"
        elif up_to_date:
            txt = f"Up to date: installed v{res.get('localVer')} == upstream {res.get('remoteTag')} ({res.get('remoteSha')})"
        else:
            txt = f"Update available: installed v{res.get('localVer')} -> upstream {res.get('remoteTag')} ({res.get('remoteSha')})"
        return {
            "content": [{"type": "text", "text": txt}],
            "structuredContent": res,
        }

    if name in ("open_amadeus", "amadeus_react"):
        global _TTS_SEQ, _BG_TTS_THREADS
        jp_text = str(args.get("jpText") or "").strip()[:200]
        en_text = str(args.get("enText") or "").strip()[:200]
        vi_text = str(args.get("viText") or "").strip()[:200]
        msg_raw = str(args.get("message") or "").strip()
        explicit_tts = str(args.get("ttsText") or "").strip()[:200]
        req_lang = str(args.get("ttsLanguage") or "").strip()
        req_speaker = str(args.get("speaker") or "").strip().lower()
        trigger_call = bool(args.get("incomingCall"))

        pre_state = load_state(state_path)
        pref_lang = str(pre_state.get("ttsLanguage") or "Japanese")
        eff_lang = req_lang if req_lang in VALID_TTS_LANGUAGES else pref_lang
        if not vi_text and msg_raw and eff_lang == "Vietnamese":
            # Strip optional leading Japanese quote 「...」 — so Vietnamese TTS reads clean Vietnamese
            vi_fallback = re.sub(r"^\s*「[^」]+」\s*[—\-–:]\s*", "", msg_raw).strip()
            vi_text = vi_fallback[:200]
        if explicit_tts:
            spoken_text = explicit_tts
        elif eff_lang == "Vietnamese" and vi_text:
            spoken_text = vi_text
        elif eff_lang == "English" and en_text:
            spoken_text = en_text
        elif eff_lang == "Japanese" and jp_text:
            spoken_text = jp_text
        elif eff_lang == "Auto":
            spoken_text = jp_text or en_text or vi_text
        elif en_text and not jp_text:
            spoken_text = en_text
            if not req_lang:
                eff_lang = "English"
        else:
            spoken_text = ""

        eff_speaker = req_speaker if req_speaker in VALID_TTS_SPEAKERS else (
            "phone" if trigger_call else str(pre_state.get("ttsSpeaker") or "kurisu")
        )
        in_game_mode = bool(pre_state.get("gameMode", False))
        running_game = _detect_running_game(_PLUGIN_ROOT_ACTIVE)
        if running_game:
            threading.Thread(
                target=stop_tts_service,
                args=(data_dir, DEFAULT_TTS_URL, f"game:{running_game}"),
                daemon=True,
            ).start()
        want_tts = bool(
            spoken_text
            and not pre_state.get("systemPurged")
            and bool(pre_state.get("ttsEnabled", True))
            and not trigger_call
        )
        cached_tts = lookup_cached_tts(data_dir, spoken_text, eff_speaker, eff_lang) if want_tts else None
        async_tts_pending = bool(want_tts and cached_tts is None and not in_game_mode and not running_game)

        with _TTS_SEQ_LOCK:
            _TTS_SEQ += 1
            my_tts_seq = _TTS_SEQ

        now = time.time()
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
            else:
                inc_pre = state.get("incomingCall")
                if isinstance(inc_pre, dict) and inc_pre.get("active") and not is_active_incoming_call(state, now):
                    changed = True
                if cached_tts is not None:
                    tts_id, tts_mime = cached_tts
                    stop_prior_afplay(data_dir)
                    state["ttsAudioId"] = tts_id
                    state["ttsMime"] = tts_mime
                    state["ttsText"] = spoken_text
                    state["ttsPendingUntil"] = 0.0
                    if isinstance(voice, str) and voice in VALID_VOICES and voice:
                        state["voiceKey"] = voice
                    state["voiceNonce"] = int(state.get("voiceNonce") or 0) + 1
                    state["lastVoiceAt"] = now
                    state["lastAgentVoiceAt"] = now
                    tm = state.get("taskMetrics")
                    if isinstance(tm, dict):
                        tm["agentSpokeInTurn"] = True
                    changed = True
                elif async_tts_pending:
                    # Immediately show mood + subtitle and return to LLM in <10ms; background thread will trigger voiceNonce!
                    stop_prior_afplay(data_dir)
                    state["lastAgentVoiceAt"] = now
                    state["ttsPendingUntil"] = now + 25.0
                    tm = state.get("taskMetrics")
                    if isinstance(tm, dict):
                        tm["agentSpokeInTurn"] = True
                    changed = True
                elif isinstance(voice, str) and voice in VALID_VOICES and voice:
                    stop_prior_afplay(data_dir)
                    state["ttsAudioId"] = ""
                    state["ttsMime"] = ""
                    state["ttsText"] = ""
                    state["ttsPendingUntil"] = 0.0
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
                ev_tag = "CALL" if trigger_call else ("TTS" if (cached_tts or async_tts_pending) else "AMADEUS")
                log_msg = (call_reason or state["line"])[:72]
                log.append({"t": now, "ev": ev_tag, "msg": log_msg})
                state["log"] = log[-24:]
                append_interaction_history(state, ev_tag, state["mood"], call_reason or state["line"], f"tts:{eff_speaker}" if (cached_tts or async_tts_pending) else (voice or ""), now)
                save_state(state_path, state)
            elif not state_path.exists():
                save_state(state_path, state)

        if async_tts_pending:
            fallback_vk = voice if (isinstance(voice, str) and voice in VALID_VOICES and voice) else ""
            spawn_voice_nonce = int(state.get("voiceNonce") or 0)

            def _bg_tts_worker():
                ensure_tts_service_running(_PLUGIN_ROOT_ACTIVE, data_dir, DEFAULT_TTS_URL)
                res = synthesize_dynamic_tts(data_dir, spoken_text, eff_speaker, language=eff_lang)
                with _TTS_SEQ_LOCK:
                    if my_tts_seq != _TTS_SEQ:
                        return
                done_now = time.time()
                with state_lock(data_dir):
                    st = load_state(state_path)
                    if st.get("systemPurged"):
                        return
                    st["ttsPendingUntil"] = 0.0
                    # Never talk over a fresh active Incoming Call or a newer user/agent voice that already fired
                    if is_active_incoming_call(st, done_now):
                        save_state(state_path, st)
                        return
                    if int(st.get("voiceNonce") or 0) > spawn_voice_nonce:
                        save_state(state_path, st)
                        return
                    if res is not None:
                        aid, mime = res
                        st["ttsAudioId"] = aid
                        st["ttsMime"] = mime
                        st["ttsText"] = spoken_text
                        if fallback_vk:
                            st["voiceKey"] = fallback_vk
                        st["voiceNonce"] = int(st.get("voiceNonce") or 0) + 1
                        st["lastVoiceAt"] = done_now
                        st["lastAgentVoiceAt"] = done_now
                        st["lastEvent"] = "AgentReact"
                        st["updatedAt"] = done_now
                        save_state(state_path, st)
                    elif fallback_vk:
                        st["ttsAudioId"] = ""
                        st["ttsMime"] = ""
                        st["ttsText"] = ""
                        st["voiceKey"] = fallback_vk
                        st["voiceNonce"] = int(st.get("voiceNonce") or 0) + 1
                        st["lastVoiceAt"] = done_now
                        st["lastAgentVoiceAt"] = done_now
                        st["lastEvent"] = "AgentReact"
                        st["updatedAt"] = done_now
                        save_state(state_path, st)
                    else:
                        save_state(state_path, st)

            _BG_TTS_THREADS = [t for t in _BG_TTS_THREADS if t.is_alive()]
            bg = threading.Thread(target=_bg_tts_worker, daemon=True)
            bg.start()
            _BG_TTS_THREADS.append(bg)

        call_note = " [INCOMING CALL TRIGGERED]" if trigger_call else ""
        lang_tag = {"English": "EN", "Japanese": "JP", "Vietnamese": "VI"}.get(eff_lang, eff_lang)
        if cached_tts is not None:
            tts_note = f" [TTS_CACHE:{eff_speaker}/{lang_tag}]"
        elif async_tts_pending:
            tts_note = f" [TTS_ASYNC:{eff_speaker}/{lang_tag}]"
        else:
            tts_note = ""
        summary = f"Amadeus Kurisu [{state['mood']}] (WL {state['worldline']}){call_note}{tts_note}: {state['line']}"
        return {
            "content": [{"type": "text", "text": summary}],
            "structuredContent": state,
        }

    if name == "amadeus_sync":
        action = str(args.get("action") or "poll")
        client_id = str(args.get("clientId") or "").strip()[:48]
        is_active_view = bool(args.get("isActiveView", True))
        has_focus = bool(args.get("hasFocus", False))

        if action == "get_tts_audio":
            aid = str(args.get("ttsAudioId") or "")
            loaded = load_tts_audio_b64(data_dir, aid)
            if loaded is None:
                return {
                    "content": [{"type": "text", "text": "missing"}],
                    "structuredContent": {"ttsAudioId": aid, "ttsMime": "", "ttsB64": ""},
                }
            mime, b64 = loaded
            return {
                "content": [{"type": "text", "text": "ok"}],
                "structuredContent": {"ttsAudioId": aid, "ttsMime": mime, "ttsB64": b64},
            }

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
                inc_poll = state.get("incomingCall")
                if isinstance(inc_poll, dict) and inc_poll.get("active") and not is_active_incoming_call(state, now):
                    dirty = True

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
                    "gameMode": state.get("gameMode", False),
                    "ttsEnabled": state.get("ttsEnabled", True),
                    "ttsSpeaker": state.get("ttsSpeaker", "kurisu"),
                    "ttsLanguage": state.get("ttsLanguage", "Japanese"),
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

            if action == "unload_vram":
                threading.Thread(
                    target=stop_tts_service,
                    args=(data_dir, DEFAULT_TTS_URL, "manual_unload"),
                    daemon=True,
                ).start()
                log = state.get("log") if isinstance(state.get("log"), list) else []
                log.append({"t": now, "ev": "SYS", "msg": "Đã xả sạch VRAM Local TTS (0 MB) để nhường GPU."})
                state["log"] = log[-24:]
                state["updatedAt"] = now
                save_state(state_path, state)
                return {
                    "content": [{"type": "text", "text": "ok"}],
                    "structuredContent": state,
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
                state["ttsAudioId"] = ""
                state["ttsMime"] = ""
                state["ttsText"] = ""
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
                if isinstance(args.get("gameMode"), bool):
                    prev_gm = bool(state.get("gameMode", False))
                    state["gameMode"] = args["gameMode"]
                    if args["gameMode"]:
                        threading.Thread(
                            target=stop_tts_service,
                            args=(data_dir, DEFAULT_TTS_URL, "game_mode"),
                            daemon=True,
                        ).start()
                        if not prev_gm:
                            log = state.get("log") if isinstance(state.get("log"), list) else []
                            log.append({"t": now, "ev": "SYS", "msg": "Game Mode ON — đã tắt Local TTS và xả sạch VRAM."})
                            state["log"] = log[-24:]
                    elif prev_gm:
                        log = state.get("log") if isinstance(state.get("log"), list) else []
                        log.append({"t": now, "ev": "SYS", "msg": "Game Mode OFF — Local TTS sẽ tự bật lại khi trò chuyện."})
                        state["log"] = log[-24:]
                if isinstance(args.get("ttsEnabled"), bool):
                    state["ttsEnabled"] = args["ttsEnabled"]
                    if not args["ttsEnabled"]:
                        threading.Thread(
                            target=stop_tts_service,
                            args=(data_dir, DEFAULT_TTS_URL, "tts_disabled"),
                            daemon=True,
                        ).start()
                if isinstance(args.get("ttsSpeaker"), str) and args["ttsSpeaker"].strip().lower() in VALID_TTS_SPEAKERS:
                    state["ttsSpeaker"] = args["ttsSpeaker"].strip().lower()
                if isinstance(args.get("ttsLanguage"), str) and args["ttsLanguage"].strip() in VALID_TTS_LANGUAGES:
                    state["ttsLanguage"] = args["ttsLanguage"].strip()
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

    global _PLUGIN_ROOT_ACTIVE
    plugin_root = pathlib.Path(ns.plugin_root)
    _PLUGIN_ROOT_ACTIVE = plugin_root
    data_dir = pathlib.Path(ns.data_dir)
    state_path = data_dir / "amadeus_state.json"
    html_path = pathlib.Path(ns.app_html) if ns.app_html else (plugin_root / "assets" / "amadeus-app.html")

    # Warm-start bundled TTS microservice silently in the background (non-blocking, zero console window)
    if TTS_AUTOSTART:
        def _warm_tts():
            try:
                st0 = load_state(state_path)
                if (
                    bool(st0.get("ttsEnabled", True))
                    and not bool(st0.get("gameMode", False))
                    and not bool(st0.get("systemPurged", False))
                    and not _detect_running_game(plugin_root)
                ):
                    ensure_tts_service_running(plugin_root, data_dir, DEFAULT_TTS_URL)
            except Exception:
                pass
        threading.Thread(target=_warm_tts, daemon=True).start()

    active_threads: list[threading.Thread] = []

    def _run_tool_async(rid, tool_name, tool_args):
        try:
            res = handle_tool_call(tool_name, tool_args, state_path, plugin_root)
            send_result(rid, res)
        except Exception as exc:
            send_error(rid, -32603, f"Tool error ({tool_name}): {exc}")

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
            try:
                res = handle_tool_call(t_name, t_args, state_path, plugin_root)
                send_result(req_id, res)
            except Exception as exc:
                send_error(req_id, -32603, f"Tool error ({t_name}): {exc}")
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

    for th in active_threads:
        th.join(timeout=30.0)
    for bg in _BG_TTS_THREADS:
        bg.join(timeout=30.0)


if __name__ == "__main__":
    main()
