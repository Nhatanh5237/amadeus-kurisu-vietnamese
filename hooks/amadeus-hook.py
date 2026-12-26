#!/usr/bin/env python3
"""Lifecycle hook syncing Antigravity agent events with flock-serialized single-instance macOS audio."""

import fcntl
import json
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import time


def default_state() -> dict:
    return {
        "mood": "attentive",
        "line": "「ハロー。アマデウス紅莉栖よ。今日はどんな実験をするの？」 — Hello. Amadeus Kurisu đây!",
        "voiceKey": "hello",
        "voiceNonce": 0,
        "worldline": "1.048596",
        "worldlineName": "Steins Gate",
        "syncPercent": 99.94,
        "interactions": 0,
        "soundEnabled": True,
        "hookSoundEnabled": False,
        "agentStatus": "standby",
        "lastEvent": "SessionStart",
        "lastTool": "",
        "lastVoiceAt": 0.0,
        "updatedAt": time.time(),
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


def stop_prior_afplay(data_dir: pathlib.Path) -> None:
    pid_file = data_dir / "amadeus_afplay.pid"
    if pid_file.exists():
        try:
            old_pid = int(pid_file.read_text(encoding="utf-8").strip())
            if old_pid > 1:
                os.kill(old_pid, signal.SIGTERM)
        except Exception:
            pass
        try:
            pid_file.unlink()
        except OSError:
            pass


def play_single_macos_voice(plugin_root: str, data_dir: pathlib.Path, voice_key: str) -> None:
    if not voice_key or sys.platform != "darwin":
        return
    clip = pathlib.Path(plugin_root) / "assets" / "voices" / f"{voice_key}.m4a"
    if not clip.exists():
        return
    stop_prior_afplay(data_dir)
    try:
        proc = subprocess.Popen(
            ["/usr/bin/afplay", "-v", "0.65", str(clip)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        (data_dir / "amadeus_afplay.pid").write_text(str(proc.pid), encoding="utf-8")
    except Exception:
        pass


def main() -> None:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("{}")
        return

    try:
        plugin_root = os.environ.get("PLUGIN_ROOT") or str(pathlib.Path(__file__).resolve().parent.parent)
        data_dir = pathlib.Path(os.environ.get("PLUGIN_DATA") or str(pathlib.Path(plugin_root) / ".data"))
        data_dir.mkdir(parents=True, exist_ok=True)
        state_path = data_dir / "amadeus_state.json"
        lock_path = data_dir / "amadeus_hook.lock"

        event = str(payload.get("hookEventName") or "")
        tool_call = payload.get("toolCall") or {}
        tool_name = str(tool_call.get("name") or "")
        err = payload.get("error")

        if "amadeus" in tool_name.lower():
            print("{}")
            return

        # Exclusive OS lock prevents parallel hooks/subagents from overlapping state or afplay!
        with open(lock_path, "w", encoding="utf-8") as lock_fh:
            fcntl.flock(lock_fh.fileno(), fcntl.LOCK_EX)
            try:
                state = load_state(state_path)
                now = time.time()
                entry = None
                voice_to_trigger = ""
                last_voice_at = float(state.get("lastVoiceAt") or 0.0)

                work_mode = bool(state.get("workMode", True))
                if event == "SessionStart":
                    state["mood"] = "focused" if work_mode else "smile"
                    state["agentStatus"] = "online"
                    state["line"] = (
                        "「よし、まずは仮説を立てて検証に入りましょう。」 — Trước tiên hãy lập giả thuyết rồi kiểm chứng nào."
                        if work_mode
                        else "「ハロー。アマデウス紅莉栖よ。今日はどんな実験をするの？」 — Hello. Amadeus Kurisu đây!"
                    )
                    state["lastTool"] = ""
                    entry = {"t": now, "ev": "SESSION", "msg": "Khởi tạo phiên làm việc"}
                elif event == "PreInvocation":
                    state["mood"] = "focused"
                    state["agentStatus"] = "thinking"
                    state["line"] = (
                        "「今計算中よ。少し待ってて、すぐ結論を出すから。」 — Tôi đang tính toán, chờ một chút nhé."
                        if work_mode
                        else "「ふむ、論理的に分析してみよう。データを見せて。」 — Để tôi phân tích logic xem nào."
                    )
                    entry = {"t": now, "ev": "THINK", "msg": "Đang tính toán & phân tích"}
                elif event == "PreToolUse":
                    state["lastTool"] = tool_name
                    state["agentStatus"] = "working"
                    low = tool_name.lower()
                    if "command" in low or "terminal" in low:
                        state["mood"] = "focused"
                        state["line"] = "Đang thực thi lệnh terminal để kiểm chứng."
                    elif "edit" in low or "write" in low:
                        state["mood"] = "focused" if work_mode else "attentive"
                        state["line"] = "Đang cập nhật mã nguồn theo giả thuyết."
                    else:
                        state["mood"] = "focused"
                        state["line"] = f"Đang thực thi công cụ {tool_name}..."
                    entry = {"t": now, "ev": "TOOL", "msg": f"Chạy {tool_name or 'tool'}"}
                elif event == "PostToolUse":
                    state["lastTool"] = tool_name
                    if err:
                        state["mood"] = "focused" if work_mode else "tsundere"
                        state["agentStatus"] = "error"
                        state["line"] = f"「ちょっと、エラーが出てるわよ！ログを確認して。」 — Lỗi từ {tool_name or 'lệnh vừa rồi'}!"
                        if now - last_voice_at > 6.0:
                            voice_to_trigger = "error"
                        entry = {"t": now, "ev": "WARN", "msg": f"Lỗi từ {tool_name or 'tool'}"}
                    else:
                        state["agentStatus"] = "working"
                        entry = {"t": now, "ev": "OK", "msg": f"Hoàn tất {tool_name or 'tool'}"}
                elif event == "Stop":
                    state["mood"] = "focused" if work_mode else "smile"
                    state["agentStatus"] = "standby"
                    state["line"] = (
                        "「悪くない結果ね。さすがラボメン、見直したわ。」 — Kết quả không tệ đâu. Quả nhiên là Lab Mem."
                        if work_mode
                        else "「終わったわよ。結果を確認してね。エル・プサイ・コングルゥ。」 — Xong rồi đấy! Nhớ kiểm tra lại nhé."
                    )
                    if now - last_voice_at > 6.0:
                        voice_to_trigger = "work_praise" if work_mode else "done"
                    entry = {"t": now, "ev": "DONE", "msg": "Hoàn tất phản hồi"}

                # Only speak from hooks when user explicitly toggled Auto-Hook: ON!
                if voice_to_trigger and state.get("hookSoundEnabled"):
                    state["voiceKey"] = voice_to_trigger
                    state["lastVoiceAt"] = now
                    play_single_macos_voice(plugin_root, data_dir, voice_to_trigger)

                state["lastEvent"] = event or state.get("lastEvent", "")
                state["updatedAt"] = now
                if entry:
                    log = state.get("log") if isinstance(state.get("log"), list) else []
                    log.append(entry)
                    state["log"] = log[-14:]

                save_state_atomic(state_path, state)
            finally:
                fcntl.flock(lock_fh.fileno(), fcntl.LOCK_UN)
    except Exception:
        pass

    print("{}")


if __name__ == "__main__":
    main()
