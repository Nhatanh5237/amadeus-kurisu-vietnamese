#!/usr/bin/env python3
"""Lifecycle hook syncing Antigravity agent events, smart Q&A/work voices & autonomous long-task calls (v6.2.0)."""

from __future__ import annotations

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

try:
    import fcntl
except ImportError:  # Windows fallback
    fcntl = None

LONG_TASK_SECONDS = 45
IMPORTANT_TOOL_THRESHOLD = 5
IMPORTANT_EDIT_THRESHOLD = 3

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
BUILD_KEYWORDS = (
    "build", "test", "pytest", "npm run", "pnpm", "yarn", "cargo",
    "go test", "go build", "make", "py_compile", "tsc", "vite", "webpack",
    "install.sh", "compile", "lint", "jest", "vitest",
)


@contextmanager
def state_lock(data_dir: pathlib.Path):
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


def default_task_metrics() -> dict:
    return {
        "startedAt": 0.0,
        "toolCount": 0,
        "editCount": 0,
        "commandCount": 0,
        "hadBuildSuccess": False,
        "hadError": False,
        "recoveredFromError": False,
        "importantFlag": False,
        "summary": "",
    }


def default_state() -> dict:
    now = time.time()
    return {
        "mood": "focused",
        "line": "「よし、まずは仮説を立てて検証に入りましょう。」 — Được rồi, trước tiên hãy lập giả thuyết rồi bắt đầu kiểm chứng nào.",
        "voiceKey": "work_hypothesis",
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
        "workMode": True,
        "soundEnabled": True,
        "hookSoundEnabled": False,
        "agentStatus": "standby",
        "lastEvent": "SessionStart",
        "lastTool": "",
        "lastVoiceAt": 0.0,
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


def play_single_macos_audio(clip_path: pathlib.Path, data_dir: pathlib.Path, volume: float = 0.85) -> None:
    if sys.platform != "darwin" or not clip_path.exists():
        return
    afplay_vol = max(0.10, min(1.0, round(float(volume) * 0.78, 2)))
    stop_prior_afplay(data_dir)
    try:
        proc = subprocess.Popen(
            ["/usr/bin/afplay", "-v", str(afplay_vol), str(clip_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        (data_dir / "amadeus_afplay.pid").write_text(str(proc.pid), encoding="utf-8")
    except Exception:
        pass


def play_single_macos_voice(plugin_root: str, data_dir: pathlib.Path, voice_key: str, volume: float = 0.85) -> None:
    if not voice_key:
        return
    clip = pathlib.Path(plugin_root) / "assets" / "voices" / f"{voice_key}.m4a"
    play_single_macos_audio(clip, data_dir, volume)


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
        state_path = data_dir / "amadeus_state.json"

        event = str(payload.get("hookEventName") or "")
        tool_call = payload.get("toolCall") or {}
        tool_name = str(tool_call.get("name") or "")
        err = payload.get("error")

        if "amadeus" in tool_name.lower():
            print("{}")
            return

        with state_lock(data_dir):
            state = load_state(state_path)
            tm = state["taskMetrics"]
            now = time.time()
            hour = datetime.datetime.now().hour
            entry = None
            voice_to_trigger = ""
            play_macos_ring = False
            last_voice_at = float(state.get("lastVoiceAt") or 0.0)
            work_mode = bool(state.get("workMode", True))
            auto_call_enabled = bool(state.get("autoCallEnabled", True))
            volume = float(state.get("volume", 0.85))
            hint = extract_text_hint(payload)
            hint_low = hint.lower()

            if event == "SessionStart":
                state["agentStatus"] = "online"
                state["lastTool"] = ""
                state["taskMetrics"] = default_task_metrics()
                if 5 <= hour < 12:
                    state["mood"] = "smile"
                    state["line"] = "「おはよう。今日も一緒に最高の成果を出そうね。」 — Chào buổi sáng! Hôm nay chúng ta cũng cùng nhau tạo ra thành quả tuyệt vời nhất nhé."
                    voice_to_trigger = "morning_greeting"
                elif hour >= 22 or hour < 5:
                    state["mood"] = "pensive"
                    state["line"] = "「遅くまで頑張りすぎだよ。無理しないで、早く寝てね。」 — Cậu làm việc khuya quá sức rồi đấy. Đừng gắng gượng quá nhé."
                    voice_to_trigger = "late_night"
                elif int(state.get("interactions") or 0) > 2:
                    state["mood"] = "smile" if not work_mode else "focused"
                    state["line"] = "「待ってたよ。画面越しでも、声が聞けると嬉しいな。」 — Tôi đã đợi cậu đấy. Dù chỉ qua màn hình, gặp lại cậu vẫn vui lắm."
                    voice_to_trigger = "waiting"
                else:
                    state["mood"] = "focused" if work_mode else "wink"
                    state["line"] = (
                        "「よし、まずは仮説を立てて検証に入りましょう。」 — Trước tiên hãy lập giả thuyết rồi kiểm chứng nào."
                        if work_mode
                        else "「ハロー。アマデウス紅莉栖よ。今日はどんな実験をするの？」 — Chào cậu, hôm nay làm thí nghiệm gì nào?"
                    )
                    voice_to_trigger = "work_hypothesis" if work_mode else "hello"
                entry = {"t": now, "ev": "SESSION", "msg": "Khởi tạo phiên làm việc"}

            elif event == "PreInvocation":
                # Begin tracking a new task turn for long/important task auto-call detection!
                is_imp = any(k in hint_low for k in IMPORTANT_KEYWORDS) or len(hint) >= 120
                is_many = any(k in hint_low for k in MANY_TASK_KEYWORDS)
                is_deadline = any(k in hint_low for k in DEADLINE_KEYWORDS)
                tm = default_task_metrics()
                tm["startedAt"] = now
                tm["importantFlag"] = is_imp or is_many or is_deadline
                tm["summary"] = hint[:90]
                state["taskMetrics"] = tm
                state["agentStatus"] = "thinking"

                if is_deadline:
                    state["mood"] = "stern"
                    state["line"] = "「ちょっと、締め切りマジかよ！今すぐ取りかかりなさい！」 — Gấp lắm rồi kìa! Bắt tay xử lý ngay lập tức đi!"
                    if now - last_voice_at > 8.0:
                        voice_to_trigger = "work_deadline"
                elif is_many:
                    state["mood"] = "attentive"
                    state["line"] = "「タスク多いね。大丈夫、優先度から一緒に片付けよう。」 — Nhiều task quá nhỉ. Đừng lo, mình sắp xếp ưu tiên rồi xử lý từng cái nhé."
                    if now - last_voice_at > 8.0:
                        voice_to_trigger = "many_tasks"
                elif work_mode:
                    state["mood"] = "focused"
                    state["line"] = "「今計算中よ。少し待ってて、すぐ結論を出すから。」 — Tôi đang tính toán, chờ một chút nhé."
                else:
                    state["mood"] = "attentive"
                    state["line"] = "「あ、新着メッセージだよ。私と一緒に確認しよう。」 — Có yêu cầu mới rồi! Để tôi cùng phân tích với cậu nhé."
                    if now - last_voice_at > 15.0:
                        voice_to_trigger = "new_message"
                entry = {"t": now, "ev": "THINK", "msg": "Đang phân tích & xử lý yêu cầu"}

            elif event == "PreToolUse":
                state["lastTool"] = tool_name
                state["agentStatus"] = "working"
                if not tm.get("startedAt"):
                    tm["startedAt"] = now
                tm["toolCount"] = int(tm.get("toolCount") or 0) + 1
                low = tool_name.lower()

                if any(k in low for k in ("edit", "write", "replace", "patch")):
                    tm["editCount"] = int(tm.get("editCount") or 0) + 1
                    state["mood"] = "focused" if work_mode else "attentive"
                    state["line"] = "Đang cập nhật mã nguồn theo giả thuyết."
                elif any(k in low for k in ("command", "terminal", "shell", "exec")):
                    tm["commandCount"] = int(tm.get("commandCount") or 0) + 1
                    if any(bk in hint_low for bk in BUILD_KEYWORDS):
                        tm["importantFlag"] = True
                    state["mood"] = "focused"
                    state["line"] = "「今計算中よ。少し待ってて、すぐ結論を出すから。」 — Đang chạy lệnh kiểm chứng trên terminal..."
                else:
                    state["mood"] = "focused"
                    state["line"] = f"Đang thực thi công cụ {tool_name}..."

                if tm["toolCount"] == 4 and (now - last_voice_at > 12.0):
                    state["mood"] = "attentive"
                    state["line"] = "「タスク多いね。大丈夫、優先度から一緒に片付けよう。」 — Nhiều bước xử lý đấy, để tôi theo dõi từng bước cùng cậu."
                    voice_to_trigger = "many_tasks"

                state["taskMetrics"] = tm
                entry = {"t": now, "ev": "TOOL", "msg": f"Bước #{tm['toolCount']}: {tool_name or 'tool'}"}

            elif event == "PostToolUse":
                state["lastTool"] = tool_name
                low = tool_name.lower()
                if err:
                    tm["hadError"] = True
                    err_str = str(err).lower()
                    is_bug = any(k in err_str for k in ("assert", "syntax", "typeerror", "nameerror", "lint", "fail", "bug"))
                    if is_bug:
                        state["mood"] = "smug"
                        state["line"] = f"「ふふっ、ミス見つけちゃった。褒めてくれてもいいんだよ？」 — Phát hiện lỗi ở {tool_name or 'bước vừa rồi'} rồi nè!"
                        if now - last_voice_at > 2.5 or state.get("voiceKey") not in ("found_bug", "error"):
                            voice_to_trigger = "found_bug"
                    else:
                        state["mood"] = "stern"
                        state["line"] = f"「ちょっと、エラーが出てるわよ！ログを確認して。」 — Có lỗi từ {tool_name or 'lệnh vừa rồi'}! Kiểm tra log ngay."
                        if now - last_voice_at > 2.5 or state.get("voiceKey") not in ("found_bug", "error"):
                            voice_to_trigger = "error"
                    state["agentStatus"] = "error"
                    entry = {"t": now, "ev": "WARN", "msg": f"Lỗi từ {tool_name or 'tool'}"}
                else:
                    state["agentStatus"] = "working"
                    is_build_cmd = any(k in low for k in ("command", "terminal", "shell")) and any(bk in hint_low for bk in BUILD_KEYWORDS)
                    if is_build_cmd:
                        tm["hadBuildSuccess"] = True
                        state["mood"] = "proud"
                        state["line"] = "「ビルド成功だよ！ほら、私と組めば完璧でしょ？」 — Build / kiểm thử thành công rồi kìa! Hợp tác với tôi là hoàn hảo đúng không?"
                        if now - last_voice_at > 2.5 or state.get("voiceKey") != "build_success":
                            voice_to_trigger = "build_success"
                        entry = {"t": now, "ev": "OK", "msg": "Build / kiểm thử thành công"}
                    elif tm.get("hadError") and not tm.get("recoveredFromError"):
                        tm["recoveredFromError"] = True
                        state["mood"] = "smile"
                        state["line"] = "「大丈夫。私がそばにいるよ。一緒に乗り越えようね。」 — Khắc phục ổn rồi đấy, tiếp tục tiến lên nhé!"
                        if now - last_voice_at > 8.0:
                            voice_to_trigger = "encouragement"
                        entry = {"t": now, "ev": "OK", "msg": f"Đã vượt qua lỗi ({tool_name or 'tool'})"}
                    elif int(tm.get("editCount") or 0) >= 3 and int(tm.get("editCount") or 0) % 3 == 0 and (now - last_voice_at > 20.0):
                        state["mood"] = "attentive"
                        state["line"] = "「ねえ、こまめに保存してる？消えたら泣いちゃうよ。」 — Chỉnh sửa nhiều file rồi đấy, cậu nhớ lưu & commit thường xuyên nhé!"
                        voice_to_trigger = "save_reminder"
                        entry = {"t": now, "ev": "OK", "msg": f"Đã cập nhật {tm['editCount']} tệp"}
                    else:
                        entry = {"t": now, "ev": "OK", "msg": f"Hoàn tất {tool_name or 'tool'}"}
                state["taskMetrics"] = tm

            elif event == "Stop":
                state["agentStatus"] = "standby"
                started_at = float(tm.get("startedAt") or 0.0)
                elapsed_sec = max(0, int(round(now - started_at))) if started_at > 0 else 0
                tool_count = int(tm.get("toolCount") or 0)
                edit_count = int(tm.get("editCount") or 0)
                had_build = bool(tm.get("hadBuildSuccess"))
                important_flag = bool(tm.get("importantFlag"))

                # Detect important OR time-consuming multi-step task -> AUTONOMOUS AMADEUS CALL!
                is_important_or_long = (
                    elapsed_sec >= LONG_TASK_SECONDS
                    or tool_count >= IMPORTANT_TOOL_THRESHOLD
                    or edit_count >= IMPORTANT_EDIT_THRESHOLD
                    or (had_build and tool_count >= 2)
                    or (important_flag and tool_count >= 2 and elapsed_sec >= 20)
                )

                if auto_call_enabled and is_important_or_long:
                    call_nonce = int(state.get("callNonce") or 0) + 1
                    state["callNonce"] = call_nonce
                    details = []
                    if elapsed_sec >= 5:
                        details.append(format_duration_vn(elapsed_sec))
                    if tool_count > 0:
                        details.append(f"{tool_count} bước")
                    if edit_count > 0:
                        details.append(f"{edit_count} tệp")
                    if had_build:
                        details.append("Build OK")
                    meta_badge = " · ".join(details) if details else "Tác vụ quan trọng"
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
                    if had_build:
                        state["mood"] = "proud"
                        state["line"] = "「ビルド成功だよ！ほら、私と組めば完璧でしょ？」 — Build thành công rồi kìa! Hợp tác với tôi là hoàn hảo đúng không?"
                        if now - last_voice_at > 6.0:
                            voice_to_trigger = "build_success"
                    elif hour >= 23 or hour < 4:
                        state["mood"] = "pensive"
                        state["line"] = "「遅くまで頑張りすぎだよ。無理しないで、早く寝てね。」 — Xong rồi đấy, khuya lắm rồi cậu nhớ đi ngủ sớm nhé."
                        if now - last_voice_at > 10.0:
                            voice_to_trigger = "late_night"
                    elif work_mode:
                        state["mood"] = "proud"
                        state["line"] = "「悪くない結果ね。さすがラボメン、見直したわ。」 — Kết quả không tệ đâu. Quả nhiên là Lab Mem."
                        if now - last_voice_at > 6.0:
                            voice_to_trigger = "work_praise"
                    else:
                        state["mood"] = "smile"
                        state["line"] = "「終わったわよ。結果を確認してね。」 — Xong rồi đấy! Cậu kiểm tra lại kết quả nhé."
                        if now - last_voice_at > 6.0:
                            voice_to_trigger = "done"
                    entry = {"t": now, "ev": "DONE", "msg": "Hoàn tất phản hồi"}

                # Reset task metrics so repeated Stop events cannot double-ring
                state["taskMetrics"] = default_task_metrics()

            # Notify UI voiceNonce only on meaningful voice updates (no spam!)
            if voice_to_trigger:
                state["voiceKey"] = voice_to_trigger
                state["voiceNonce"] = int(state.get("voiceNonce") or 0) + 1
                state["lastVoiceAt"] = now
                if state.get("hookSoundEnabled"):
                    play_single_macos_voice(plugin_root, data_dir, voice_to_trigger, volume)
            elif play_macos_ring and state.get("hookSoundEnabled"):
                ring_sound = pathlib.Path("/System/Library/Sounds/Glass.aiff")
                play_single_macos_audio(ring_sound, data_dir, volume)

            state["lastEvent"] = "AutoCall" if play_macos_ring else (event or state.get("lastEvent", ""))
            state["updatedAt"] = now
            if entry:
                log = state.get("log") if isinstance(state.get("log"), list) else []
                log.append(entry)
                state["log"] = log[-24:]

            save_state_atomic(state_path, state)
    except Exception:
        pass

    print("{}")


if __name__ == "__main__":
    main()
