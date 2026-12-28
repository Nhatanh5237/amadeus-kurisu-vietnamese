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

MAX_CACHE_FILES = 200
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


def make_handler(backend, cache: DiskCache):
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
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "backend": backend.name,
                        "mode": getattr(backend, "quant_mode", backend.name),
                        "speakers": list(VALID_SPEAKERS),
                        "cacheCount": cache.count(),
                    },
                )
                return
            self._send_json(404, {"ok": False, "error": "Not found"})

        def do_POST(self) -> None:
            if self.path.rstrip("/") != "/tts":
                self._send_json(404, {"ok": False, "error": "Not found"})
                return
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
    args = parser.parse_args()

    backend = create_backend(args.backend)
    cache = DiskCache(pathlib.Path(args.cache_dir))
    if hasattr(backend, "warmup"):
        threading.Thread(target=backend.warmup, daemon=True).start()
    server = ThreadingHTTPServer((args.host, args.port), make_handler(backend, cache))
    print(
        f"[Amadeus TTS] Listening on http://{args.host}:{args.port} "
        f"(backend={backend.name}, cache={cache.count()} clips)",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
