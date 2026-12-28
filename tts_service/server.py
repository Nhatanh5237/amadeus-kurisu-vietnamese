#!/usr/bin/env python3
"""Lightweight persistent HTTP TTS microservice for Amadeus Kurisu (with disk LRU cache)."""

from __future__ import annotations

import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import pathlib
import threading
import time

from backends import VALID_SPEAKERS, create_backend, normalize_speaker, normalize_tts_text
from game_guard import detect_running_game, query_gpu_vram_pressure

MAX_CACHE_FILES = 200
DEFAULT_IDLE_UNLOAD_SEC = 3600  # Auto-release 100% VRAM after 1 hour of inactivity
WATCHDOG_POLL_SEC = 10
VRAM_PRESSURE_CHECK_EVERY = 3  # Check nvidia-smi every 30s (3 * 10s) when loaded
CACHE_LOCK = threading.Lock()


class DiskCache:
    def __init__(self, cache_dir: pathlib.Path, max_files: int = MAX_CACHE_FILES):
        self.cache_dir = cache_dir
        self.max_files = max_files
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def key_for(self, text: str, speaker: str, language: str) -> str:
        raw = f"{speaker}|{language}|{text}".encode("utf-8")
        return hashlib.sha256(raw).hexdigest()[:24]

    def get(self, key: str) -> tuple[bytes, str] | None:
        with CACHE_LOCK:
            for ext, mime in ((".wav", "audio/wav"), (".mp3", "audio/mpeg"), (".ogg", "audio/ogg")):
                p = self.cache_dir / f"{key}{ext}"
                if p.is_file():
                    try:
                        os.utime(p, None)
                        return p.read_bytes(), mime
                    except OSError:
                        return None
        return None

    def put(self, key: str, data: bytes, mime: str) -> None:
        ext = ".mp3" if "mpeg" in mime else (".ogg" if "ogg" in mime else ".wav")
        with CACHE_LOCK:
            target = self.cache_dir / f"{key}{ext}"
            tmp = self.cache_dir / f".{key}.tmp"
            try:
                tmp.write_bytes(data)
                os.replace(tmp, target)
            except OSError:
                try:
                    tmp.unlink(missing_ok=True)
                except OSError:
                    pass
            self._evict_locked()

    def count(self) -> int:
        with CACHE_LOCK:
            return sum(1 for p in self.cache_dir.iterdir() if p.is_file() and not p.name.startswith("."))

    def _evict_locked(self) -> None:
        files = [p for p in self.cache_dir.iterdir() if p.is_file() and not p.name.startswith(".")]
        if len(files) <= self.max_files:
            return
        files.sort(key=lambda p: p.stat().st_mtime)
        for old in files[: len(files) - self.max_files]:
            try:
                old.unlink()
            except OSError:
                pass


def make_handler(backend, cache: DiskCache, runtime_state: dict, request_shutdown):
    class TTSHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:
            ts = time.strftime("%H:%M:%S")
            print(f"[{ts}] {self.address_string()} {fmt % args}", flush=True)

        def _send_json(self, status: int, obj: dict) -> None:
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path.rstrip("/") == "/health":
                idle_sec = int(max(0.0, time.monotonic() - runtime_state["last_activity_at"]))
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "backend": backend.name,
                        "mode": getattr(backend, "quant_mode", backend.name),
                        "viMode": getattr(backend, "vi_mode", "none"),
                        "rvcLoaded": bool(getattr(backend, "rvc_loaded", False)),
                        "loaded": bool(getattr(backend, "is_loaded", True)),
                        "idleSec": idle_sec,
                        "idleUnloadSec": runtime_state["idle_unload_sec"],
                        "gameWatchdog": runtime_state["game_watchdog"],
                        "speakers": list(VALID_SPEAKERS),
                        "cacheCount": cache.count(),
                    },
                )
                return
            self._send_json(404, {"ok": False, "error": "Not found"})

        def do_POST(self) -> None:
            route = self.path.rstrip("/")
            if route == "/unload":
                unloaded = backend.unload(reason="manual") if hasattr(backend, "unload") else False
                self._send_json(200, {"ok": True, "unloaded": bool(unloaded), "mode": getattr(backend, "quant_mode", backend.name)})
                return

            if route == "/shutdown":
                reason = "manual"
                try:
                    length = int(self.headers.get("Content-Length") or 0)
                    if 0 < length <= 4096:
                        data = json.loads(self.rfile.read(length).decode("utf-8"))
                        if isinstance(data, dict) and data.get("reason"):
                            reason = str(data["reason"])[:64]
                except Exception:
                    pass
                self._send_json(200, {"ok": True, "action": "shutdown", "reason": reason})
                threading.Thread(target=request_shutdown, args=(reason, 0.08), daemon=True).start()
                return

            if route != "/tts":
                self._send_json(404, {"ok": False, "error": "Not found"})
                return
            runtime_state["last_activity_at"] = time.monotonic()
            try:
                length = int(self.headers.get("Content-Length") or 0)
                if length <= 0 or length > 32768:
                    self._send_json(400, {"ok": False, "error": "Invalid body length"})
                    return
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                text = normalize_tts_text(str(body.get("text") or ""))
                speaker = normalize_speaker(body.get("speaker"))
                language = str(body.get("language") or "Japanese").strip() or "Japanese"
            except Exception as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
                return

            cache_key = cache.key_for(text, speaker, language)
            hit = cache.get(cache_key)
            if hit is not None:
                audio_bytes, mime = hit
                self.send_response(200)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(len(audio_bytes)))
                self.send_header("X-TTS-Cache", "HIT")
                self.send_header("X-TTS-Speaker", speaker)
                self.send_header("X-TTS-Backend", backend.name)
                self.end_headers()
                self.wfile.write(audio_bytes)
                return

            t0 = time.monotonic()
            try:
                audio_bytes, mime = backend.synthesize(text=text, speaker=speaker, language=language)
            except Exception as exc:
                self._send_json(502, {"ok": False, "error": f"{backend.name} synthesis failed: {exc}"})
                return
            finally:
                runtime_state["last_activity_at"] = time.monotonic()

            cache.put(cache_key, audio_bytes, mime)
            elapsed_ms = int((time.monotonic() - t0) * 1000)
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(audio_bytes)))
            self.send_header("X-TTS-Cache", "MISS")
            self.send_header("X-TTS-Speaker", speaker)
            self.send_header("X-TTS-Backend", backend.name)
            self.send_header("X-TTS-Latency-Ms", str(elapsed_ms))
            self.end_headers()
            self.wfile.write(audio_bytes)

    return TTSHandler


def _load_dotenv(env_path: pathlib.Path) -> None:
    if not env_path.is_file():
        return
    try:
        for raw in env_path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v
    except OSError:
        pass


def main() -> None:
    _load_dotenv(pathlib.Path(__file__).resolve().parent / ".env")
    parser = argparse.ArgumentParser(description="Amadeus Kurisu TTS Microservice")
    parser.add_argument("--host", default=os.environ.get("TTS_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("TTS_PORT", "8765")))
    parser.add_argument("--backend", default=os.environ.get("TTS_BACKEND", "hf_space"))
    parser.add_argument("--cache-dir", default=str(pathlib.Path(__file__).resolve().parent / ".cache"))
    parser.add_argument(
        "--idle-unload-sec",
        type=int,
        default=int(os.environ.get("TTS_IDLE_UNLOAD_SEC", str(DEFAULT_IDLE_UNLOAD_SEC))),
        help="Auto-release 100%% VRAM and exit after this many seconds of inactivity (default: 3600 = 1h; 0 disables).",
    )
    parser.add_argument(
        "--no-game-watchdog",
        action="store_true",
        help="Disable automatic VRAM release when a heavy game or 3D app is detected.",
    )
    parser.add_argument("--pid-file", default="", help="Optional PID file to unlink on clean shutdown.")
    args = parser.parse_args()

    game_watchdog = (
        not args.no_game_watchdog
        and os.environ.get("TTS_GAME_WATCHDOG", "1").strip().lower() not in ("0", "false", "no")
    )
    runtime_state = {
        "last_activity_at": time.monotonic(),
        "idle_unload_sec": max(0, int(args.idle_unload_sec)),
        "game_watchdog": bool(game_watchdog),
    }

    backend = create_backend(args.backend)
    cache = DiskCache(pathlib.Path(args.cache_dir))

    shutdown_lock = threading.Lock()
    shutdown_started = {"flag": False}
    server_holder: list[ThreadingHTTPServer] = []

    def request_shutdown(reason: str = "manual", delay_sec: float = 0.0) -> None:
        with shutdown_lock:
            if shutdown_started["flag"]:
                return
            shutdown_started["flag"] = True
        if delay_sec > 0:
            time.sleep(delay_sec)
        print(f"[Amadeus TTS] Shutting down to release 100% VRAM/RAM (reason={reason})", flush=True)
        if hasattr(backend, "unload"):
            try:
                backend.unload(reason=reason)
            except Exception:
                pass
        if args.pid_file:
            try:
                p = pathlib.Path(args.pid_file)
                if p.is_file() and p.read_text(encoding="utf-8").strip() == str(os.getpid()):
                    p.unlink(missing_ok=True)
            except OSError:
                pass
        if server_holder:
            try:
                server_holder[0].shutdown()
            except Exception:
                pass

    server = ThreadingHTTPServer(
        (args.host, args.port),
        make_handler(backend, cache, runtime_state, request_shutdown),
    )
    server_holder.append(server)

    if hasattr(backend, "warmup"):
        # Skip GPU warmup if a heavy game is already running at launch
        if game_watchdog and detect_running_game():
            print("[Amadeus TTS] Heavy game already active — skipping GPU warmup.", flush=True)
        else:
            threading.Thread(target=backend.warmup, daemon=True).start()

    # Background resource watchdog for Local CUDA backend:
    # 1) After 1 hour (3600s) idle -> free 100% VRAM & exit cleanly (auto-restarts on next chat)
    # 2) When a heavy game launches (or dedicated GPU VRAM gets critically low) -> free 100% VRAM immediately
    if backend.name == "local" and (runtime_state["idle_unload_sec"] > 0 or game_watchdog):
        def _resource_watchdog() -> None:
            tick = 0
            low_vram_streak = 0
            while not shutdown_started["flag"]:
                time.sleep(WATCHDOG_POLL_SEC)
                if shutdown_started["flag"]:
                    break
                if getattr(backend, "is_busy", False):
                    continue
                tick += 1

                # Rule 1: 1-hour idle timeout -> release 100% VRAM & RAM
                idle_limit = runtime_state["idle_unload_sec"]
                if idle_limit > 0:
                    idle_sec = time.monotonic() - runtime_state["last_activity_at"]
                    if idle_sec >= idle_limit:
                        request_shutdown(reason=f"idle_{int(idle_sec)}s")
                        return

                # Rule 2: Heavy game detection (<2ms Win32 scan)
                if game_watchdog:
                    game = detect_running_game()
                    if game:
                        request_shutdown(reason=f"game_detected:{game}")
                        return

                    # Rule 3: Fallback GPU VRAM + sustained heavy 3D load check (every 30s when model is resident)
                    if getattr(backend, "is_loaded", False) and (tick % VRAM_PRESSURE_CHECK_EVERY == 0):
                        vinfo = query_gpu_vram_pressure()
                        if vinfo is not None:
                            free_mib, total_mib, gpu_util = vinfo
                            if total_mib <= 6144 and free_mib < 200 and gpu_util >= 60:
                                low_vram_streak += 1
                                if low_vram_streak >= 2:
                                    request_shutdown(reason=f"vram_pressure:{free_mib}MiB_free_gpu{gpu_util}pct")
                                    return
                            else:
                                low_vram_streak = 0

        threading.Thread(target=_resource_watchdog, daemon=True).start()

    print(
        f"[Amadeus TTS] Listening on http://{args.host}:{args.port} "
        f"(backend={backend.name}, idle_unload={runtime_state['idle_unload_sec']}s, "
        f"game_watchdog={game_watchdog}, cache={cache.count()} clips)",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if hasattr(backend, "unload"):
            try:
                backend.unload(reason="exit")
            except Exception:
                pass
        server.server_close()


if __name__ == "__main__":
    main()
