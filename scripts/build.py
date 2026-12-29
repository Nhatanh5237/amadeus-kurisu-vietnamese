#!/usr/bin/env python3
"""Zero-dependency deterministic bundler for Amadeus Kurisu — Steins;Gate 0 (v7.4.0).

Compiles modular sources under src/ (index.html, styles.css, js/*.js, sprites/*)
together with assets/voice-expressions.json and assets/voices/*.m4a into the
single-file SEP-1865 MCP App bundle at assets/amadeus-app.html.

Usage:
  python3 scripts/build.py           # Build assets/amadeus-app.html
  python3 scripts/build.py --check   # Verify assets/amadeus-app.html is up-to-date (CI mode)
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
SRC_DIR = REPO / "src"
OUT_HTML = REPO / "assets" / "amadeus-app.html"
VOICE_CFG_PATH = REPO / "assets" / "voice-expressions.json"

WARN_HTML_BYTES = int(6.5 * 1024 * 1024)
MAX_HTML_BYTES = 10 * 1024 * 1024  # 10 MiB SEP-1865 hard ceiling

MIME_MAP = {
    ".webp": "image/webp",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".svg": "image/svg+xml",
    ".m4a": "audio/mp4",
    ".mp3": "audio/mpeg",
}


def encode_data_uri(rel_path: str) -> str:
    fp = (REPO / rel_path).resolve()
    if not fp.is_file():
        raise FileNotFoundError(f"Missing build asset: {rel_path}")
    ext = fp.suffix.lower()
    mime = MIME_MAP.get(ext, "application/octet-stream")
    b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def encode_raw_b64(rel_path: str) -> str:
    fp = (REPO / rel_path).resolve()
    if not fp.is_file():
        raise FileNotFoundError(f"Missing raw base64 asset: {rel_path}")
    return base64.b64encode(fp.read_bytes()).decode("ascii")


def build_voice_b64_json(ve_cfg: dict) -> str:
    voices = ve_cfg.get("voices") or {}
    payload = {}
    for key in sorted(voices.keys()):
        rel = voices[key]["file"]
        payload[key] = encode_raw_b64(rel)
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def expand_asset_tokens(text: str) -> str:
    text = re.sub(r"\{\{ASSET:([^}]+)\}\}", lambda m: encode_data_uri(m.group(1).strip()), text)
    text = re.sub(r"\{\{B64:([^}]+)\}\}", lambda m: encode_raw_b64(m.group(1).strip()), text)
    return text


def minify_css(css: str) -> str:
    """Safe, deterministic CSS comment & whitespace trimmer (zero behavior change)."""
    css = re.sub(r"/\*[\s\S]*?\*/", "", css)
    lines = [ln.strip() for ln in css.splitlines() if ln.strip()]
    return "\n".join(lines)


def render_bundle() -> str:
    tpl = (SRC_DIR / "index.html").read_text(encoding="utf-8")
    tpl = re.sub(r"<!--[\s\S]*?-->", "", tpl)
    css = minify_css((SRC_DIR / "styles.css").read_text(encoding="utf-8"))

    js_files = sorted((SRC_DIR / "js").glob("*.js"))
    if not js_files:
        raise RuntimeError("No JavaScript source files found in src/js/")
    js = "".join(p.read_text(encoding="utf-8") for p in js_files)

    ve_cfg = json.loads(VOICE_CFG_PATH.read_text(encoding="utf-8"))
    voice_b64_json = build_voice_b64_json(ve_cfg)
    ve_cfg_json = json.dumps(ve_cfg, ensure_ascii=False, separators=(",", ":"))

    js = js.replace("{{VOICE_B64_JSON}}", voice_b64_json)
    js = js.replace("{{VOICE_EXPRESSION_CONFIG_JSON}}", ve_cfg_json)
    js = expand_asset_tokens(js)

    html = tpl.replace("{{INLINE_CSS}}", css).replace("{{INLINE_JS}}", js)
    html = expand_asset_tokens(html)

    leftover = re.findall(r"\{\{[A-Z0-9_:-][^}]*\}\}", html)
    if leftover:
        raise RuntimeError(f"Unresolved build tokens remaining: {leftover[:5]}")
    return html


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Build or verify Amadeus single-file MCP App bundle.")
    parser.add_argument("--check", action="store_true", help="Verify assets/amadeus-app.html matches src/ without overwriting.")
    args = parser.parse_args()

    compiled = render_bundle()
    compiled_bytes = compiled.encode("utf-8")
    size_bytes = len(compiled_bytes)
    size_mib = size_bytes / (1024 * 1024)
    digest = hashlib.sha256(compiled_bytes).hexdigest()

    if size_bytes > MAX_HTML_BYTES:
        print(f"[FAIL] Compiled bundle exceeds 10.0 MiB SEP-1865 limit: {size_mib:.3f} MiB", file=sys.stderr)
        return 1
    if size_bytes > WARN_HTML_BYTES:
        print(f"[WARN] Bundle approaching 10.0 MiB cap: {size_mib:.3f} MiB", file=sys.stderr)

    if args.check:
        if not OUT_HTML.is_file():
            print(f"[FAIL] Missing compiled bundle: {OUT_HTML}", file=sys.stderr)
            return 1
        existing_bytes = OUT_HTML.read_bytes()
        if existing_bytes != compiled_bytes:
            print(
                "[FAIL] assets/amadeus-app.html is out of sync with src/ or assets/. "
                "Run: python3 scripts/build.py",
                file=sys.stderr,
            )
            return 1
        print(f"[OK] Build parity verified: assets/amadeus-app.html = {size_mib:.3f} MiB (sha256={digest[:12]})")
        return 0

    OUT_HTML.write_bytes(compiled_bytes)
    print(f"[BUILT] assets/amadeus-app.html ({size_mib:.3f} MiB, sha256={digest[:12]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
