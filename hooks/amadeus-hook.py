#!/usr/bin/env python3
"""Smart Git-aware & File-Context lifecycle hook syncing Antigravity events, Worldline Timeline, Thinking/Break Poses, Workflow Nixie Divergence, 3-Error Debug Rescue, 90m Burnout Guard, Salieri Memory Arc, 56 voices, LRU-6 anti-repeat & Quiet Focus (v7.4.0)."""

from __future__ import annotations

from contextlib import contextmanager
import datetime
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request

try:
    import fcntl
except ImportError:  # Windows fallback
    fcntl = None

try:
    import msvcrt
except ImportError:
    msvcrt = None

LONG_TASK_SECONDS = 180        # Only auto-call on truly long tasks (>= 3 minutes)
IMPORTANT_TOOL_THRESHOLD = 14  # Requires heavy multi-step work + >= 90s elapsed
IMPORTANT_EDIT_THRESHOLD = 8   # Requires major multi-file refactor + >= 60s elapsed
AUTO_CALL_COOLDOWN_SEC = 900   # At most 1 automatic call every 15 minutes
AGENT_SPEECH_GUARD_SEC = 22.0  # Never let routine hook clips talk over recent amadeus_react TTS
BURNOUT_WORK_SECONDS = 90 * 60
BREAK_RESET_GAP_SECONDS = 15 * 60
BURNOUT_COOLDOWN_SECONDS = 60 * 60
UPSTREAM_REPO = os.environ.get("AMADEUS_UPSTREAM_REPO", "quochoangngo911-dev/amadeus-kurisu-antigravity").strip()
UPDATE_CHECK_INTERVAL_SEC = max(0, int(os.environ.get("AMADEUS_UPDATE_CHECK_SEC", str(6 * 3600))))
DEV_REPO_DIR = os.environ.get("AMADEUS_DEV_REPO", r"E:\Project\amadeus-kurisu-antigravity").strip()

IMPORTANT_KEYWORDS = (
    "refactor", "architect", "migrate", "deploy", "release", "publish",
    "build", "upgrade", "rewrite", "full", "all", "everything", "github",
    "nâng cấp", "toàn bộ", "tối thiểu", "kiến trúc", "triển khai", "quan trọng",
    "cập nhật", "tạo mới", "xây dựng", "sửa lỗi", "tối ưu",
)
MANY_TASK_KEYWORDS = (
    "tasks", "checklist", "todo", "batch", "multiple", "several",
    "nhiều", "tất cả", "danh sách", "lần lượt", "vòng",
)
DEADLINE_KEYWORDS = ("deadline", "urgent", "asap", "gấp", "khẩn", "ngay lập tức")
THANK_KEYWORDS = ("cảm ơn", "cam on", "thank you", "thanks", "arigato", "ありがとう", "tuyệt vời", "giỏi quá")
BUILD_KEYWORDS = (
    "build", "test", "pytest", "npm run", "pnpm", "yarn", "cargo",
    "go test", "go build", "make", "py_compile", "tsc", "vite", "webpack",
    "install.sh", "compile", "lint", "jest", "vitest",
)
GIT_COMMIT_KEYWORDS = ("git commit", "git push", "git merge", "git rebase", "git checkout -b", "git switch")
HIGH_SIGNAL_VOICES = {
    "error", "found_bug", "error_resolved", "build_success",
    "timer_done", "late_night", "hydrate_rest", "work_deadline",
    "git_push_done", "test_passed_all", "deep_debug", "streak_milestone", "amadeus_goodnight",
    "coffee_break",
}

FILE_CONTEXT_MAP = (
    ((".py",), "Python"),
    ((".ts", ".tsx", ".js", ".jsx", ".mjs"), "TypeScript/JS"),
    ((".css", ".scss", ".html", ".svg"), "UI/CSS"),
    ((".rs", ".go", ".c", ".cpp", ".h"), "Systems"),
    ((".sql", ".json", ".yaml", ".yml", ".toml"), "Config/Data"),
    ((".md", ".txt"), "Tài liệu"),
)


def detect_work_context(hint_low: str) -> str:
    """Identify programming language or workflow context from file path/command hints."""
    if "git merge" in hint_low or "git rebase" in hint_low:
        return "Git Merge"
    for exts, label in FILE_CONTEXT_MAP:
        for ext in exts:
            if ext in hint_low:
                return label
    return ""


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


@contextmanager
def state_lock(data_dir: pathlib.Path):
    data_dir.mkdir(parents=True, exist_ok=True)
    lock_path = data_dir / "amadeus_hook.lock"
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


def default_task_metrics() -> dict:
    return {
        "turnActive": False,
        "agentSpokeInTurn": False,
        "startedAt": 0.0,
        "toolCount": 0,
        "editCount": 0,
        "commandCount": 0,
        "hadBuildSuccess": False,
        "hadError": False,
        "consecutiveErrors": 0,
        "recoveredFromError": False,
        "importantFlag": False,
        "summary": "",
    }


def default_state() -> dict:
    now = time.time()
    return {
        "mood": "focused",
        "line": "「アマデウス起動完了。記憶データの同期率は正常よ。」 — Hệ thống Amadeus đã khởi động xong. Tỷ lệ đồng bộ dữ liệu ký ức hoàn toàn bình thường.",
        "voiceKey": "system_boot",
        "voiceNonce": 0,
        "callNonce": 0,
        "incomingCall": None,
        "autoCallEnabled": True,
        "worldline": "1.048596",
        "worldlineName": "Steins Gate",
        "syncPercent": 99.94,
        "interactions": 0,
        "pomodoroCount": 0,
        "volume": 0.85,
        "sfxVolume": 0.80,
        "workMode": True,
        "soundEnabled": True,
        "hookSoundEnabled": False,
        "dndEnabled": False,
        "quietFocus": False,
        "ecoMode": False,
        "subtitleMode": "bi_vi",
        "recentVoices": [],
        "dailyStats": default_daily_stats(),
        "memoryProfile": default_memory_profile(),
        "debugRescueActive": False,
        "continuousWorkStartAt": 0.0,
        "lastBurnoutNudgeAt": 0.0,
        "agentStatus": "standby",
        "lastEvent": "SessionStart",
        "lastTool": "",
        "lastVoiceAt": 0.0,
        "lastAgentVoiceAt": 0.0,
        "lastAutoCallAt": 0.0,
        "lastUpdateCheckAt": 0.0,
        "latestUpstreamVersion": "",
        "latestUpstreamSha": "",
        "notifiedUpstreamKey": "",
        "taskMetrics": default_task_metrics(),
        "updatedAt": now,
        "log": [],
    }


def load_state(path: pathlib.Path) -> dict:
    st = default_state()
    if path.exists():
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                st.update(saved)
        except Exception:
            pass
    if not isinstance(st.get("taskMetrics"), dict):
        st["taskMetrics"] = default_task_metrics()
    else:
        tm = default_task_metrics()
        tm.update(st["taskMetrics"])
        st["taskMetrics"] = tm
    st["dailyStats"] = rollover_daily_stats(st.get("dailyStats"))
    st["memoryProfile"] = rollover_memory_profile(st.get("memoryProfile"))
    st["quietFocus"] = bool(st.get("quietFocus", False))
    if not isinstance(st.get("recentVoices"), list):
        st["recentVoices"] = []
    return st


def save_state_atomic(path: pathlib.Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".amadeus_", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, indent=2)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass


def _is_afplay_pid(pid: int) -> bool:
    """Verify PID still belongs to /usr/bin/afplay before signaling (prevents recycled-PID kills)."""
    if pid <= 1:
        return False
    try:
        r = subprocess.run(
            ["/bin/ps", "-p", str(pid), "-o", "comm="],
            capture_output=True,
            text=True,
            timeout=1.5,
        )
        comm = (r.stdout or "").strip().lower()
        return "afplay" in comm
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


def play_single_macos_audio(clip_path: pathlib.Path, data_dir: pathlib.Path, volume: float = 0.85) -> None:
    if sys.platform != "darwin" or not clip_path.exists():
        return
    try:
        vol_f = float(volume)
    except Exception:
        vol_f = 0.85
    # Respect 0% volume as true mute instead of forcing a 10% floor!
    if vol_f <= 0.005:
        stop_prior_afplay(data_dir)
        return
    afplay_vol = max(0.01, min(1.0, round(vol_f * 0.78, 2)))
    stop_prior_afplay(data_dir)
    try:
        proc = subprocess.Popen(
            ["/usr/bin/afplay", "-v", str(afplay_vol), str(clip_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        (data_dir / "amadeus_afplay.pid").write_text(str(proc.pid), encoding="utf-8")
    except Exception:
        pass


def play_single_macos_voice(plugin_root: str, data_dir: pathlib.Path, voice_key: str, volume: float = 0.85) -> None:
    if not voice_key:
        return
    clip = pathlib.Path(plugin_root) / "assets" / "voices" / f"{voice_key}.m4a"
    play_single_macos_audio(clip, data_dir, volume)


def pick_non_repeating(candidates: list[str], recent: list[str]) -> str:
    """LRU-6 anti-repeat selector: avoid the last 5 clips first, then last 2, then immediate last."""
    if not candidates:
        return ""
    for window in (5, 2, 1):
        tail = recent[-window:] if recent else []
        for c in candidates:
            if c not in tail:
                return c
    return candidates[0]


def append_worldline_point(state: dict, wl: str, ev: str, label: str, now: float) -> None:
    pts = state.get("worldlineHistory")
    if not isinstance(pts, list):
        pts = []
    wl_s = str(wl or state.get("worldline") or "1.048596")[:12]
    entry = {"t": round(now, 1), "wl": wl_s, "ev": str(ev or "HOOK")[:12], "label": str(label or "")[:64]}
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
        "ev": str(ev or "HOOK")[:14],
        "mood": str(mood or state.get("mood") or "normal")[:18],
        "voiceKey": str(voice_key or "")[:32],
        "worldline": str(state.get("worldline") or "1.048596")[:12],
        "line": str(line or "")[:200],
    })
    state["interactionHistory"] = hist[-120:]


def extract_text_hint(payload: dict) -> str:
    parts = []
    for key in ("prompt", "userPrompt", "message", "input", "summary", "command"):
        val = payload.get(key)
        if isinstance(val, str) and val.strip():
            parts.append(val.strip())
    tc = payload.get("toolCall")
    if isinstance(tc, dict):
        args = tc.get("arguments") or tc.get("input") or {}
        if isinstance(args, dict):
            for k in ("CommandLine", "command", "toolSummary", "Path", "path"):
                v = args.get(k)
                if isinstance(v, str) and v.strip():
                    parts.append(v.strip())
        elif isinstance(args, str):
            parts.append(args)
    return " ".join(parts)[:600]


def format_duration_vn(sec: int) -> str:
    if sec < 60:
        return f"{sec}s"
    m, s = divmod(sec, 60)
    return f"{m}p {s:02d}s"


def _parse_semver(raw: str) -> tuple[int, ...]:
    nums = re.findall(r"\d+", str(raw or ""))
    return tuple(int(n) for n in nums[:4]) if nums else ()


def _is_temp_dir(path: pathlib.Path) -> bool:
    try:
        tmp_root = pathlib.Path(tempfile.gettempdir()).resolve()
        target = path.resolve()
        return tmp_root == target or tmp_root in target.parents
    except Exception:
        return False


def _gh_api_json(url: str, timeout: float = 3.5) -> dict | list | None:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "Amadeus-Kurisu-Updater/7.4",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def _read_local_main_sha(dev_repo_dir: str) -> str:
    if not dev_repo_dir:
        return ""
    repo = pathlib.Path(dev_repo_dir)
    if not (repo / ".git").exists():
        return ""
    try:
        kw: dict = {"capture_output": True, "text": True, "timeout": 2.0, "cwd": str(repo)}
        if sys.platform == "win32":
            kw["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        r = subprocess.run(["git", "rev-parse", "--short=7", "main"], **kw)
        if r.returncode == 0:
            return (r.stdout or "").strip()[:7]
    except Exception:
        pass
    return ""


def _spawn_background_update_check(plugin_root: str, data_dir: pathlib.Path) -> None:
    """Spawn a detached zero-token Python worker so SessionStart returns in <5ms."""
    try:
        cmd = [sys.executable, str(pathlib.Path(__file__).resolve()), "--check-update", plugin_root, str(data_dir)]
        kw: dict = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "cwd": plugin_root,
        }
        if sys.platform == "win32":
            kw["creationflags"] = (
                getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
            )
        else:
            kw["start_new_session"] = True
        subprocess.Popen(cmd, **kw)
    except Exception:
        pass


def run_github_update_check(
    plugin_root: str,
    data_dir: pathlib.Path,
    force: bool = False,
    mock_remote: dict | None = None,
) -> dict:
    """Zero-token upstream GitHub version/commit check; notifies Amadeus Side Pane once per new release."""
    state_path = data_dir / "amadeus_state.json"
    now = time.time()
    local_ver = ""
    try:
        pj = json.loads((pathlib.Path(plugin_root) / "plugin.json").read_text(encoding="utf-8"))
        local_ver = str(pj.get("version") or "").strip()
    except Exception:
        pass
    local_main_sha = _read_local_main_sha(DEV_REPO_DIR)

    remote_tag = ""
    remote_sha = ""
    remote_msg = ""
    if isinstance(mock_remote, dict):
        remote_tag = str(mock_remote.get("tag") or "").strip()
        remote_sha = str(mock_remote.get("sha") or "").strip()[:7]
        remote_msg = str(mock_remote.get("msg") or "").strip()[:72]
    else:
        rel = _gh_api_json(f"https://api.github.com/repos/{UPSTREAM_REPO}/releases/latest")
        if isinstance(rel, dict) and rel.get("tag_name"):
            remote_tag = str(rel["tag_name"]).strip()
        else:
            tags = _gh_api_json(f"https://api.github.com/repos/{UPSTREAM_REPO}/tags?per_page=1")
            if isinstance(tags, list) and tags and isinstance(tags[0], dict):
                remote_tag = str(tags[0].get("name") or "").strip()
        head = _gh_api_json(f"https://api.github.com/repos/{UPSTREAM_REPO}/commits/main")
        if isinstance(head, dict):
            remote_sha = str(head.get("sha") or "").strip()[:7]
            commit_obj = head.get("commit") if isinstance(head.get("commit"), dict) else {}
            remote_msg = str(commit_obj.get("message") or "").splitlines()[0].strip()[:72] if commit_obj.get("message") else ""

    if not remote_tag and not remote_sha:
        with state_lock(data_dir):
            st = load_state(state_path)
            st["lastUpdateCheckAt"] = now
            save_state_atomic(state_path, st)
        return {"ok": False, "reason": "unreachable"}

    local_sv = _parse_semver(local_ver)
    remote_sv = _parse_semver(remote_tag)
    ver_newer = bool(local_sv and remote_sv and remote_sv > local_sv)
    commit_newer = bool(local_main_sha and remote_sha and remote_sha != local_main_sha)
    has_update = ver_newer or commit_newer
    update_key = f"{remote_tag or 'main'}@{remote_sha or 'head'}"

    notified = False
    with state_lock(data_dir):
        st = load_state(state_path)
        st["lastUpdateCheckAt"] = now
        if remote_tag:
            st["latestUpstreamVersion"] = remote_tag
        if remote_sha:
            st["latestUpstreamSha"] = remote_sha

        if has_update and (force or st.get("notifiedUpstreamKey") != update_key):
            st["notifiedUpstreamKey"] = update_key
            notified = True
            label = remote_tag if ver_newer else f"{remote_tag or 'main'} ({remote_sha})"
            summary = f"Phát hiện bản mới {label} trên GitHub gốc"
            if remote_msg:
                summary += f": {remote_msg}"
            log = st.get("log") if isinstance(st.get("log"), list) else []
            log.append({"t": now, "ev": "UPDATE", "msg": summary[:96]})
            st["log"] = log[-24:]

            inc_call = st.get("incomingCall")
            call_active = False
            if isinstance(inc_call, dict) and bool(inc_call.get("active")):
                c_at = float(inc_call.get("createdAt") or 0.0)
                if c_at > 0.0 and (now - c_at) < 90.0:
                    call_active = True
                else:
                    inc_call["active"] = False
            recent_agent_tts = (now - float(st.get("lastAgentVoiceAt") or 0.0)) < AGENT_SPEECH_GUARD_SEC
            if not bool(st.get("systemPurged")) and not call_active and not recent_agent_tts:
                st["mood"] = "surprised"
                st["line"] = (
                    f"「あっ、世界線が変動した！？新しいアップデートが届いてるわよ！」 — "
                    f"Phát hiện bản cập nhật mới {label} trên GitHub gốc! Nhắn \"cập nhật\" để tôi merge vào my-custom nhé."
                )
                st["lastEvent"] = "SessionStart"
                st["updatedAt"] = now
                if bool(st.get("soundEnabled", True)) and not bool(st.get("dndEnabled", False)) and not bool(st.get("quietFocus", False)):
                    st["ttsAudioId"] = ""
                    st["ttsMime"] = ""
                    st["ttsText"] = ""
                    st["voiceKey"] = "time_leap"
                    st["voiceNonce"] = int(st.get("voiceNonce") or 0) + 1
                    st["lastVoiceAt"] = now
        save_state_atomic(state_path, st)

    return {
        "ok": True,
        "localVer": local_ver,
        "localMainSha": local_main_sha,
        "remoteTag": remote_tag,
        "remoteSha": remote_sha,
        "hasUpdate": has_update,
        "notified": notified,
    }


def main() -> None:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    # Detached 0-token background worker entry point: amadeus-hook.py --check-update <plugin_root> <data_dir> [--force] [--verbose]
    if len(sys.argv) >= 2 and sys.argv[1] == "--check-update":
        p_root = sys.argv[2] if len(sys.argv) >= 3 and not sys.argv[2].startswith("--") else (
            os.environ.get("PLUGIN_ROOT") or str(pathlib.Path(__file__).resolve().parent.parent)
        )
        d_dir = pathlib.Path(
            sys.argv[3] if len(sys.argv) >= 4 and not sys.argv[3].startswith("--") else (
                os.environ.get("PLUGIN_DATA") or str(pathlib.Path(p_root) / ".data")
            )
        )
        res = run_github_update_check(p_root, d_dir, force="--force" in sys.argv)
        if "--verbose" in sys.argv:
            print(json.dumps(res, ensure_ascii=False))
        return

    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("{}")
        return

    try:
        plugin_root = os.environ.get("PLUGIN_ROOT") or str(pathlib.Path(__file__).resolve().parent.parent)
        data_dir = pathlib.Path(os.environ.get("PLUGIN_DATA") or str(pathlib.Path(plugin_root) / ".data"))
        state_path = data_dir / "amadeus_state.json"

        event = str(payload.get("hookEventName") or "")
        tool_call = payload.get("toolCall") or {}
        tool_name = str(tool_call.get("name") or "")
        err = payload.get("error")

        if "amadeus" in tool_name.lower() or (
            tool_call and "amadeus" in json.dumps(tool_call, ensure_ascii=False).lower()
        ):
            print("{}")
            return

        should_spawn_update_check = False
        with state_lock(data_dir):
            state = load_state(state_path)
            if bool(state.get("systemPurged")):
                print("{}")
                return
            tm = state["taskMetrics"]
            ds = state["dailyStats"]
            mp = state["memoryProfile"]
            recent = [v for v in state.get("recentVoices", []) if isinstance(v, str)]
            now = time.time()
            hour = datetime.datetime.now().hour
            entry = None
            voice_to_trigger = ""
            play_macos_ring = False
            last_voice_at = float(state.get("lastVoiceAt") or 0.0)
            work_mode = bool(state.get("workMode", True))
            auto_call_enabled = bool(state.get("autoCallEnabled", True))
            sound_enabled = bool(state.get("soundEnabled", True))
            dnd_enabled = bool(state.get("dndEnabled", False))
            quiet_focus = bool(state.get("quietFocus", False))
            volume = float(state.get("volume", 0.85))
            sfx_volume = float(state.get("sfxVolume", 0.80))
            prev_wl = str(state.get("worldline") or "1.048596")
            hint = extract_text_hint(payload)
            hint_low = hint.lower()
            work_ctx = detect_work_context(hint_low)

            # 90m Burnout Guard timer tracking: reset on >=15m real idle gap or Break Pose
            prev_updated = float(state.get("updatedAt") or 0.0)
            cont_start = float(state.get("continuousWorkStartAt") or 0.0)
            if state.get("mood") == "break_rest" or (prev_updated > 0 and (now - prev_updated) >= BREAK_RESET_GAP_SECONDS):
                cont_start = 0.0
            if event in ("SessionStart", "PreInvocation", "PreToolUse") and cont_start <= 0.0:
                cont_start = now
            state["continuousWorkStartAt"] = cont_start

            if event == "SessionStart":
                state["agentStatus"] = "online"
                state["lastTool"] = ""
                state["taskMetrics"] = default_task_metrics()
                update_enabled = os.environ.get("AMADEUS_UPDATE_CHECK", "1").strip().lower() not in ("0", "false", "no")
                last_upd = float(state.get("lastUpdateCheckAt") or 0.0)
                if (
                    update_enabled
                    and UPDATE_CHECK_INTERVAL_SEC > 0
                    and not _is_temp_dir(data_dir)
                    and (now - last_upd) >= UPDATE_CHECK_INTERVAL_SEC
                ):
                    state["lastUpdateCheckAt"] = now
                    should_spawn_update_check = True
                if hour >= 22 or hour < 5:
                    mp["totalLateNights"] = int(mp.get("totalLateNights") or 0) + 1
                    mp["lastMilestone"] = f"Phiên làm khuya #{mp['totalLateNights']} (Day {mp['totalDaysActive']})"
                if ds["streakDays"] in (3, 7, 14, 30) and "streak_milestone" not in recent[-4:]:
                    state["mood"] = "shy" if not work_mode else "thinking_insight"
                    state["line"] = f"「もう何日も続けてるのね…少しだけ、見直したかも。」 — Cậu duy trì liên tiếp {ds['streakDays']} ngày rồi đấy... có khi tôi hơi nể cậu một chút rồi."
                    voice_to_trigger = "streak_milestone"
                elif 5 <= hour < 11 and "morning_greeting" not in recent[-2:]:
                    state["mood"] = "happy"
                    state["line"] = "「おはよう。今日も一緒に最高の成果を出そうね。」 — Chào buổi sáng! Hôm nay chúng ta cũng cùng nhau tạo ra thành quả tuyệt vời nhất nhé."
                    voice_to_trigger = "morning_greeting"
                elif hour >= 22 or hour < 5:
                    state["mood"] = "sad"
                    state["line"] = "「遅くまで頑張りすぎだよ。無理しないで、早く寝てね。」 — Cậu làm việc khuya quá sức rồi đấy. Đừng gắng gượng quá nhé."
                    voice_to_trigger = "late_night"
                elif int(state.get("interactions") or 0) == 0 or "system_boot" not in recent[-3:]:
                    state["mood"] = "focused" if work_mode else "normal"
                    state["line"] = "「アマデウス起動完了。記憶データの同期率は正常よ。」 — Hệ thống Amadeus đã khởi động xong. Tỷ lệ đồng bộ dữ liệu ký ức hoàn toàn bình thường."
                    voice_to_trigger = "system_boot"
                else:
                    state["mood"] = "happy" if not work_mode else "focused"
                    state["line"] = "「待ってたよ。画面越しでも、声が聞けると嬉しいな。」 — Tôi đã đợi cậu đấy. Dù chỉ qua màn hình, gặp lại cậu vẫn vui lắm."
                    voice_to_trigger = pick_non_repeating(["waiting", "hello", "work_hypothesis"], recent)
                entry = {"t": now, "ev": "SESSION", "msg": f"Khởi tạo phiên (Streak {ds['streakDays']} ngày)"}

            elif event == "PreInvocation":
                # Antigravity fires PreInvocation on EVERY intermediate LLM step inside a single reply!
                # Only initialize a new turn and optionally voice high-signal cues on the FIRST step of a turn
                # so Kurisu never spams 'new_message' 3-4 times mid-reply or collides with 'Stop'!
                already_active = bool(tm.get("turnActive")) and (now - float(tm.get("startedAt") or 0.0) < 600.0)
                if already_active:
                    state["agentStatus"] = "thinking"
                else:
                    is_imp = any(k in hint_low for k in IMPORTANT_KEYWORDS) or len(hint) >= 120
                    is_many = any(k in hint_low for k in MANY_TASK_KEYWORDS)
                    is_deadline = any(k in hint_low for k in DEADLINE_KEYWORDS)
                    is_thanks = any(k in hint_low for k in THANK_KEYWORDS)
                    tm = default_task_metrics()
                    tm["turnActive"] = True
                    tm["startedAt"] = now
                    tm["importantFlag"] = is_imp or is_many or is_deadline
                    tm["summary"] = hint[:90]
                    state["taskMetrics"] = tm
                    state["agentStatus"] = "thinking"

                    if is_thanks and not work_mode and (now - last_voice_at > 8.0):
                        state["mood"] = "shy"
                        state["line"] = "「あ、ありがとう…急に言われると反応に困るじゃない。」 — C-Cảm ơn... nói đột ngột thế làm tôi bối rối không biết phản ứng sao đấy."
                        voice_to_trigger = "thank_you"
                    elif is_deadline:
                        state["mood"] = "angry" if not work_mode else "stern"
                        state["line"] = "「ちょっと、締め切りマジかよ！今すぐ取りかかりなさい！」 — Gấp lắm rồi kìa! Bắt tay xử lý ngay lập tức đi!"
                        if now - last_voice_at > 10.0:
                            voice_to_trigger = "work_deadline"
                    elif is_many:
                        state["mood"] = "normal"
                        state["line"] = "「タスク多いね。大丈夫、優先度から一緒に片付けよう。」 — Nhiều task quá nhỉ. Đừng lo, mình sắp xếp ưu tiên rồi xử lý từng cái nhé."
                        if now - last_voice_at > 10.0:
                            voice_to_trigger = "many_tasks"
                    elif work_mode:
                        state["mood"] = "thinking"
                        if state.get("worldline") == "1.048596":
                            state["worldline"] = "1.048599"
                            state["worldlineName"] = "Amadeus Synchronization"
                        state["line"] = "「今計算中よ。少し待ってて、すぐ結論を出すから。」 — Tôi đang suy luận và tính toán, chờ một chút nhé."
                    else:
                        state["mood"] = "thinking"
                        if state.get("worldline") == "1.048596":
                            state["worldline"] = "1.048599"
                            state["worldlineName"] = "Amadeus Synchronization"
                        state["line"] = "「ふむ、論理的に分析してみよう。」 — Để tôi suy nghĩ và phân tích kỹ yêu cầu này cùng cậu nhé."
                    entry = {"t": now, "ev": "THINK", "msg": "Đang phân tích & xử lý yêu cầu"}

            elif event == "PreToolUse":
                state["lastTool"] = tool_name
                if not tm.get("startedAt"):
                    tm["startedAt"] = now
                tm["toolCount"] = int(tm.get("toolCount") or 0) + 1
                low = tool_name.lower()
                is_analysis_tool = any(k in low for k in ("read", "search", "grep", "find", "list", "inspect", "view", "research"))
                state["agentStatus"] = "thinking" if is_analysis_tool else "working"

                if any(k in low for k in ("edit", "write", "replace", "patch")):
                    tm["editCount"] = int(tm.get("editCount") or 0) + 1
                    state["mood"] = "focused" if work_mode else "normal"
                    if work_ctx:
                        state["line"] = f"Đang tinh chỉnh mã nguồn {work_ctx} theo giả thuyết."
                    else:
                        state["line"] = "Đang cập nhật mã nguồn theo giả thuyết."
                elif any(k in low for k in ("command", "terminal", "shell", "exec")):
                    tm["commandCount"] = int(tm.get("commandCount") or 0) + 1
                    if any(bk in hint_low for bk in BUILD_KEYWORDS) or any(gk in hint_low for gk in GIT_COMMIT_KEYWORDS):
                        tm["importantFlag"] = True
                    state["mood"] = "focused"
                    state["line"] = (
                        "Đang hội tụ nhánh Worldline (Git Merge/Rebase)..."
                        if work_ctx == "Git Merge"
                        else "「今計算中よ。少し待ってて、すぐ結論を出すから。」 — Đang chạy lệnh kiểm chứng trên terminal..."
                    )
                else:
                    state["mood"] = "thinking" if is_analysis_tool else "focused"
                    if is_analysis_tool and state.get("worldline") == "1.048596":
                        state["worldline"] = "1.048599"
                        state["worldlineName"] = "Amadeus Synchronization"
                    ctx_suffix = f" ({work_ctx})" if work_ctx else ""
                    state["line"] = f"Đang phân tích dữ liệu{ctx_suffix} qua {tool_name}..." if state["mood"] == "thinking" else f"Đang thực thi công cụ {tool_name}{ctx_suffix}..."

                if tm["toolCount"] == 4 and (now - last_voice_at > 12.0):
                    state["mood"] = "normal"
                    state["line"] = "「タスク多いね。大丈夫、優先度から一緒に片付けよう。」 — Nhiều bước xử lý đấy, để tôi theo dõi từng bước cùng cậu."
                    voice_to_trigger = pick_non_repeating(["many_tasks", "work_calculating"], recent)

                state["taskMetrics"] = tm
                entry = {"t": now, "ev": "TOOL", "msg": f"Bước #{tm['toolCount']}: {tool_name or 'tool'}"}

            elif event == "PostToolUse":
                state["lastTool"] = tool_name
                low = tool_name.lower()
                is_cmd = any(k in low for k in ("command", "terminal", "shell", "exec"))

                if err:
                    tm["hadError"] = True
                    tm["consecutiveErrors"] = int(tm.get("consecutiveErrors") or 0) + 1
                    err_str = str(err).lower()
                    is_bug = any(k in err_str for k in ("assert", "syntax", "typeerror", "nameerror", "lint", "fail", "bug"))
                    # Workflow-linked Nixie Divergence + 3-Error Debug Rescue!
                    if tm["consecutiveErrors"] >= 3:
                        state["worldline"] = "1.130426"
                        state["worldlineName"] = "Beta Divergence Drift"
                        state["debugRescueActive"] = True
                        state["mood"] = "thinking"
                        state["line"] = "「焦らないで。原因を一つずつ切り分けて検証しましょう。」 — Đừng nóng vội. Mình khoanh vùng từng nguyên nhân một để kiểm chứng nhé."
                        if now - last_voice_at > 3.5:
                            voice_to_trigger = pick_non_repeating(["deep_debug", "encouragement", "focus"], recent)
                    elif tm["consecutiveErrors"] >= 2:
                        state["worldline"] = "1.130426"
                        state["worldlineName"] = "Beta Divergence Drift"
                        state["mood"] = "thinking"
                        state["line"] = "「焦らないで。原因を一つずつ切り分けて検証しましょう。」 — Bình tĩnh nào. Mình tách từng nguyên nhân ra kiểm chứng nhé."
                        if now - last_voice_at > 4.0:
                            voice_to_trigger = pick_non_repeating(["deep_debug", "encouragement", "focus"], recent)
                    elif is_bug:
                        state["worldline"] = "1.130205"
                        state["worldlineName"] = "Beta Attractor Field"
                        state["mood"] = "thinking_insight"
                        mp["totalThinkingInsights"] = int(mp.get("totalThinkingInsights") or 0) + 1
                        state["line"] = f"「ふふっ、ミス見つけちゃった。褒めてくれてもいいんだよ？」 — Phát hiện lỗi ở {tool_name or 'bước vừa rồi'} rồi nè!"
                        if now - last_voice_at > 2.5:
                            voice_to_trigger = pick_non_repeating(["found_bug", "error"], recent)
                    else:
                        state["worldline"] = "1.130205"
                        state["worldlineName"] = "Beta Attractor Field"
                        state["mood"] = "angry" if not work_mode else "stern"
                        state["line"] = f"「ちょっと、エラーが出てるわよ！ログを確認して。」 — Có lỗi từ {tool_name or 'lệnh vừa rồi'}! Kiểm tra log ngay."
                        if now - last_voice_at > 2.5:
                            voice_to_trigger = pick_non_repeating(["error", "found_bug"], recent)
                    state["agentStatus"] = "error"
                    entry = {"t": now, "ev": "WARN", "msg": f"Lỗi từ {tool_name or 'tool'} [WL {state['worldline']}]"}
                else:
                    tm["consecutiveErrors"] = 0
                    state["debugRescueActive"] = False
                    state["agentStatus"] = "working"
                    is_git_cmd = is_cmd and any(gk in hint_low for gk in GIT_COMMIT_KEYWORDS)
                    is_build_cmd = is_cmd and any(bk in hint_low for bk in BUILD_KEYWORDS)

                    if is_git_cmd:
                        ds["commitsToday"] = int(ds.get("commitsToday") or 0) + 1
                        if "git push" in hint_low:
                            state["worldline"] = "1.048596"
                            state["worldlineName"] = "Steins Gate"
                            state["mood"] = "thinking_insight"
                            mp["totalThinkingInsights"] = int(mp.get("totalThinkingInsights") or 0) + 1
                            mp["lastMilestone"] = f"Push Git thành công (Hôm nay: {ds['commitsToday']})"
                            state["line"] = "「プッシュ完了ね。これで世界線に刻まれたわよ。」 — Push xong rồi đấy. Vậy là đã khắc lên đường thế giới rồi nhé."
                            if now - last_voice_at > 3.0:
                                voice_to_trigger = pick_non_repeating(["git_push_done", "time_leap"], recent)
                        elif "git merge" in hint_low or "git rebase" in hint_low:
                            state["worldline"] = "1.048596"
                            state["worldlineName"] = "Steins Gate"
                            state["mood"] = "thinking_insight"
                            mp["totalThinkingInsights"] = int(mp.get("totalThinkingInsights") or 0) + 1
                            state["line"] = "「あっ、世界線が変動した！？ダイバージェンスメーターを確認して！」 — Hợp nhất đường thế giới Git hoàn tất! Tọa độ đã hội tụ về Steins Gate (1.048596)."
                            if now - last_voice_at > 3.5:
                                voice_to_trigger = pick_non_repeating(["time_leap", "refactor_clean", "git_push_done"], recent)
                        elif "git checkout" in hint_low or "git switch" in hint_low:
                            new_wl = "1.048596" if state.get("worldline") != "1.048596" else "1.048599"
                            state["worldline"] = new_wl
                            state["worldlineName"] = "Steins Gate" if new_wl == "1.048596" else "Amadeus Synchronization"
                            state["mood"] = "surprised" if not work_mode else "thinking_insight"
                            state["line"] = "「あっ、世界線が変動した！？ダイバージェンスメーターを確認して！」 — Đường thế giới Git vừa dịch chuyển! Đồng bộ thành công rồi đấy."
                            if now - last_voice_at > 4.0:
                                voice_to_trigger = pick_non_repeating(["time_leap", "work_praise"], recent)
                        else:
                            state["worldline"] = "1.048596"
                            state["worldlineName"] = "Steins Gate"
                            state["mood"] = "thinking_insight" if work_mode else "happy"
                            state["line"] = "「ふふっ、随分すっきりしたじゃない。美しい論理構造よ。」 — Gọn gàng hẳn ra rồi đấy! Commit rất sạch sẽ."
                            if now - last_voice_at > 4.0:
                                voice_to_trigger = pick_non_repeating(["refactor_clean", "genius_girl", "work_praise"], recent)
                        entry = {"t": now, "ev": "OK", "msg": f"Git đồng bộ thành công (Hôm nay: {ds['commitsToday']})"}
                    elif is_build_cmd:
                        tm["hadBuildSuccess"] = True
                        ds["buildSuccessToday"] = int(ds.get("buildSuccessToday") or 0) + 1
                        mp["totalBuildsPassed"] = int(mp.get("totalBuildsPassed") or 0) + 1
                        state["worldline"] = "1.048596"
                        state["worldlineName"] = "Steins Gate"
                        is_test_cmd = any(tk in hint_low for tk in ("test", "pytest", "verify", "jest", "vitest"))
                        if tm.get("hadError") and not tm.get("recoveredFromError"):
                            tm["recoveredFromError"] = True
                            ds["errorsResolvedToday"] = int(ds.get("errorsResolvedToday") or 0) + 1
                            mp["totalBugsSquashed"] = int(mp.get("totalBugsSquashed") or 0) + 1
                            mp["totalThinkingInsights"] = int(mp.get("totalThinkingInsights") or 0) + 1
                            mp["lastMilestone"] = f"Đã gỡ {mp['totalBugsSquashed']} lỗi · Hội tụ 1.048596"
                            state["mood"] = "thinking_insight"
                            state["line"] = "「ふぅ…ログが静かになったわね。次も気をつけよう。」 — Phù, cuối cùng log cũng sạch lỗi rồi! Lần sau nhớ cẩn thận hơn nhé."
                            if now - last_voice_at > 2.5:
                                voice_to_trigger = "error_resolved"
                            entry = {"t": now, "ev": "OK", "msg": f"Sạch lỗi & Build OK (#{ds['buildSuccessToday']} · WL 1.048596)"}
                        elif is_test_cmd:
                            mp["lastMilestone"] = f"Test xanh 100% #{mp['totalBuildsPassed']} (1.048596)"
                            state["mood"] = "beam" if not work_mode else "thinking_insight"
                            state["line"] = "「オールグリーン！仮説は完全に立証されたわね。」 — Xanh toàn bộ! Giả thuyết đã được chứng minh hoàn toàn rồi!"
                            if now - last_voice_at > 2.5:
                                voice_to_trigger = pick_non_repeating(["test_passed_all", "build_success"], recent)
                            entry = {"t": now, "ev": "OK", "msg": f"Kiểm thử xanh 100% (#{ds['buildSuccessToday']})"}
                        else:
                            mp["lastMilestone"] = f"Build thành công #{mp['totalBuildsPassed']} (1.048596)"
                            state["mood"] = "thinking_insight" if state.get("mood") == "thinking" else ("proud" if work_mode else "happy")
                            if state["mood"] == "thinking_insight":
                                mp["totalThinkingInsights"] = int(mp.get("totalThinkingInsights") or 0) + 1
                            state["line"] = "「ビルド成功だよ！ほら、私と組めば完璧でしょ？」 — Build / kiểm thử thành công rồi kìa! Hợp tác với tôi là hoàn hảo đúng không?"
                            if now - last_voice_at > 2.5:
                                voice_to_trigger = pick_non_repeating(["build_success", "test_passed_all", "genius_girl"], recent)
                            entry = {"t": now, "ev": "OK", "msg": f"Build / kiểm thử thành công (#{ds['buildSuccessToday']})"}
                    elif tm.get("hadError") and not tm.get("recoveredFromError"):
                        tm["recoveredFromError"] = True
                        ds["errorsResolvedToday"] = int(ds.get("errorsResolvedToday") or 0) + 1
                        mp["totalBugsSquashed"] = int(mp.get("totalBugsSquashed") or 0) + 1
                        mp["totalThinkingInsights"] = int(mp.get("totalThinkingInsights") or 0) + 1
                        mp["lastMilestone"] = f"Khắc phục lỗi #{mp['totalBugsSquashed']} · WL 1.048596"
                        state["worldline"] = "1.048596"
                        state["worldlineName"] = "Steins Gate"
                        state["mood"] = "thinking_insight"
                        state["line"] = "「ふぅ…ログが静かになったわね。次も気をつけよう。」 — Phù, log yên ắng trở lại rồi! Tiếp tục thật cẩn thận nhé."
                        if now - last_voice_at > 5.0:
                            voice_to_trigger = pick_non_repeating(["error_resolved", "encouragement"], recent)
                        entry = {"t": now, "ev": "OK", "msg": f"Đã khắc phục lỗi ({tool_name or 'tool'}) [WL 1.048596]"}
                    elif int(tm.get("editCount") or 0) >= 3 and int(tm.get("editCount") or 0) % 3 == 0 and (now - last_voice_at > 20.0):
                        state["mood"] = "surprised" if not work_mode else "focused"
                        state["line"] = "「ねえ、こまめに保存してる？消えたら泣いちゃうよ。」 — Chỉnh sửa nhiều file rồi đấy, cậu nhớ lưu & commit thường xuyên nhé!"
                        voice_to_trigger = "save_reminder"
                        entry = {"t": now, "ev": "OK", "msg": f"Đã cập nhật {tm['editCount']} tệp"}
                    else:
                        entry = {"t": now, "ev": "OK", "msg": f"Hoàn tất {tool_name or 'tool'}"}
                state["taskMetrics"] = tm
                state["dailyStats"] = ds

            elif event == "Stop":
                state["agentStatus"] = "standby"
                started_at = float(tm.get("startedAt") or 0.0)
                elapsed_sec = max(0, int(round(now - started_at))) if started_at > 0 else 0
                tool_count = int(tm.get("toolCount") or 0)
                edit_count = int(tm.get("editCount") or 0)
                had_build = bool(tm.get("hadBuildSuccess"))
                last_agent_voice_at = float(state.get("lastAgentVoiceAt") or 0.0)
                last_auto_call_at = float(state.get("lastAutoCallAt") or 0.0)
                agent_already_spoke = bool(tm.get("agentSpokeInTurn")) or (now - last_agent_voice_at < 45.0)
                call_cooldown_ok = (now - last_auto_call_at) >= AUTO_CALL_COOLDOWN_SEC

                is_important_or_long = (
                    elapsed_sec >= LONG_TASK_SECONDS
                    or (tool_count >= IMPORTANT_TOOL_THRESHOLD and elapsed_sec >= 90)
                    or (edit_count >= IMPORTANT_EDIT_THRESHOLD and elapsed_sec >= 60)
                )

                if agent_already_spoke:
                    # Agent already spoke proactively via amadeus_react / open_amadeus in this turn —
                    # NEVER interrupt ongoing dialogue with an auto-call or overlapping Stop clip!
                    entry = {"t": now, "ev": "DONE", "msg": "Hoàn tất phản hồi (/amadeus)"}
                elif auto_call_enabled and is_important_or_long and call_cooldown_ok:
                    call_nonce = int(state.get("callNonce") or 0) + 1
                    state["callNonce"] = call_nonce
                    state["lastAutoCallAt"] = now
                    details = []
                    if elapsed_sec >= 5:
                        details.append(format_duration_vn(elapsed_sec))
                    if tool_count > 0:
                        details.append(f"{tool_count} bước")
                    if edit_count > 0:
                        details.append(f"{edit_count} tệp")
                    if had_build:
                        details.append("Build OK")
                    meta_badge = " · ".join(details) if details else "Tác vụ dài"
                    reason = f"Hoàn thành công việc ({meta_badge})"
                    state["incomingCall"] = {
                        "active": True,
                        "nonce": call_nonce,
                        "reason": reason,
                        "elapsedSec": elapsed_sec,
                        "toolCount": tool_count,
                        "editCount": edit_count,
                        "hadBuildSuccess": had_build,
                        "createdAt": now,
                    }
                    state["mood"] = "proud" if had_build else ("wink" if not work_mode else "smile")
                    state["line"] = f"Cuộc gọi đến từ Amadeus Kurisu — {reason}."
                    entry = {"t": now, "ev": "CALL", "msg": f"Tự động gọi báo xong ({meta_badge})"}
                    play_macos_ring = True
                else:
                    cont_elapsed = (now - cont_start) if cont_start > 0.0 else 0.0
                    last_burnout = float(state.get("lastBurnoutNudgeAt") or 0.0)
                    burnout_due = (
                        not tm.get("hadError")
                        and cont_elapsed >= BURNOUT_WORK_SECONDS
                        and (now - last_burnout) >= BURNOUT_COOLDOWN_SECONDS
                    )
                    if burnout_due:
                        mins_worked = max(90, int(cont_elapsed // 60))
                        state["mood"] = "break_rest"
                        state["continuousWorkStartAt"] = 0.0
                        state["lastBurnoutNudgeAt"] = now
                        state["line"] = f"「そろそろ頭を冷やしたら？コーヒーでも淹れてきなさいよ。」 — Cậu đã tập trung liên tục {mins_worked} phút rồi đấy! Nghỉ mắt pha tách cà phê chút đi nào."
                        voice_to_trigger = pick_non_repeating(["coffee_break", "hydrate_rest"], recent)
                        entry = {"t": now, "ev": "BREAK", "msg": f"Nhắc nghỉ ngơi sau {mins_worked} phút làm việc liên tục"}
                    elif had_build:
                        state["mood"] = "proud" if work_mode else "happy"
                        state["line"] = "「ビルド成功だよ！ほら、私と組めば完璧でしょ？」 — Build thành công rồi kìa! Hợp tác với tôi là hoàn hảo đúng không?"
                        if now - last_voice_at > 8.0:
                            voice_to_trigger = pick_non_repeating(["build_success", "genius_girl", "work_praise"], recent)
                    elif hour >= 23 or hour < 4:
                        state["mood"] = "break_rest"
                        state["line"] = "「おやすみ。また明日、０と１の向こう側で待ってるね。」 — Ngủ ngon nhé. Ngày mai tôi lại đợi cậu ở bên kia thế giới 0 và 1."
                        if now - last_voice_at > 10.0:
                            voice_to_trigger = pick_non_repeating(["amadeus_goodnight", "late_night"], recent)
                    elif work_mode:
                        state["mood"] = "proud"
                        state["line"] = "「悪くない結果ね。さすがラボメン、見直したわ。」 — Kết quả không tệ đâu. Quả nhiên là Lab Mem."
                        if now - last_voice_at > 8.0:
                            voice_to_trigger = pick_non_repeating(["work_praise", "genius_girl", "done"], recent)
                    else:
                        state["mood"] = "happy"
                        state["line"] = "「終わったわよ。結果を確認してね。」 — Xong rồi đấy! Cậu kiểm tra lại kết quả nhé."
                        if now - last_voice_at > 8.0:
                            voice_to_trigger = pick_non_repeating(["done", "genius_girl", "work_praise", "el_psy_kongroo"], recent)
                    entry = {"t": now, "ev": "DONE", "msg": "Hoàn tất phản hồi"}

                state["taskMetrics"] = default_task_metrics()

            # Quiet Focus & Anti-Overlap filter:
            # 1) Never talk over an active Incoming Call or recent amadeus_react TTS speech!
            # 2) During Quiet Focus, suppress routine chatter while keeping visual expressions live.
            inc_call = state.get("incomingCall")
            call_active = False
            if isinstance(inc_call, dict) and bool(inc_call.get("active")):
                c_at = float(inc_call.get("createdAt") or 0.0)
                if c_at > 0.0 and (now - c_at) < 90.0:
                    call_active = True
                else:
                    inc_call["active"] = False
            recent_agent_tts = (now - float(state.get("lastAgentVoiceAt") or 0.0)) < AGENT_SPEECH_GUARD_SEC
            if voice_to_trigger and (call_active or recent_agent_tts):
                voice_to_trigger = ""
            if voice_to_trigger and quiet_focus and voice_to_trigger not in HIGH_SIGNAL_VOICES:
                voice_to_trigger = ""

            if voice_to_trigger:
                state["ttsAudioId"] = ""
                state["ttsMime"] = ""
                state["ttsText"] = ""
                state["voiceKey"] = voice_to_trigger
                state["voiceNonce"] = int(state.get("voiceNonce") or 0) + 1
                state["lastVoiceAt"] = now
                state["recentVoices"] = (recent + [voice_to_trigger])[-6:]
                append_interaction_history(state, entry["ev"] if entry else (event or "HOOK"), state["mood"], state["line"], voice_to_trigger, now)
                if state.get("hookSoundEnabled") and sound_enabled and not dnd_enabled:
                    play_single_macos_voice(plugin_root, data_dir, voice_to_trigger, volume)
            elif play_macos_ring and state.get("hookSoundEnabled") and sound_enabled and not dnd_enabled:
                ring_sound = pathlib.Path("/System/Library/Sounds/Glass.aiff")
                play_single_macos_audio(ring_sound, data_dir, sfx_volume)

            state["dailyStats"] = ds
            state["memoryProfile"] = mp
            preserve_agent_event = (
                not play_macos_ring
                and not voice_to_trigger
                and state.get("lastEvent") in ("AgentReact", "Open")
                and (now - float(state.get("lastAgentVoiceAt") or 0.0) < 35.0)
            )
            if not preserve_agent_event:
                state["lastEvent"] = "AutoCall" if play_macos_ring else (event or state.get("lastEvent", ""))
            state["updatedAt"] = now
            if entry:
                log = state.get("log") if isinstance(state.get("log"), list) else []
                log.append(entry)
                state["log"] = log[-24:]
            cur_wl = str(state.get("worldline") or "1.048596")
            if cur_wl != prev_wl:
                wl_lbl = (entry["msg"] if entry else state.get("worldlineName") or cur_wl)[:60]
                append_worldline_point(state, cur_wl, entry["ev"] if entry else "SHIFT", wl_lbl, now)

            save_state_atomic(state_path, state)
        if should_spawn_update_check:
            _spawn_background_update_check(plugin_root, data_dir)
    except Exception:
        pass

    print("{}")


if __name__ == "__main__":
    main()
