#!/usr/bin/env python3
"""Repository verification script for Amadeus Kurisu — Steins;Gate 0 (v7.4.0).

Checks zero-dependency Python syntax, JSON configs, modular src/ -> HTML build
parity, SEP-1865 <= 10 MiB HTML cap, 56-voice JP/EN parity against amadeus-app.html,
installer target parity, GitHub Actions CI, Markdown relative links/heading anchors,
Mermaid safety, and license hygiene.
"""

from __future__ import annotations

import json
import pathlib
import py_compile
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
MAX_HTML_BYTES = 10 * 1024 * 1024  # 10 MiB SEP-1865 limit


def slugify_github(heading: str) -> str:
    cleaned = []
    for ch in heading.strip().lower():
        if ch.isalnum() or ch in "- ":
            cleaned.append(ch)
    return "".join(cleaned).replace(" ", "-")


def check_python_and_json() -> tuple[dict, str]:
    for py_rel in [
        "bin/amadeus-mcp-server.py",
        "hooks/amadeus-hook.py",
        "scripts/build.py",
        "scripts/verify.py",
        "scripts/visual_test.py",
        "scripts/test_runtime.py",
        "scripts/package_release.py",
    ]:
        py_compile.compile(str(REPO / py_rel), doraise=True)

    # Verify modular build parity (src/ + assets/ -> assets/amadeus-app.html)
    bld = subprocess.run([sys.executable, str(REPO / "scripts" / "build.py"), "--check"], capture_output=True, text=True)
    assert bld.returncode == 0, f"Build parity check failed:\n{bld.stdout}\n{bld.stderr}"
    assert (REPO / ".github" / "workflows" / "verify.yml").is_file(), "Missing CI workflow .github/workflows/verify.yml"

    loaded = {}
    for jp in [
        "plugin.json",
        "mcp_config.json",
        "hooks.json",
        "assets/voice-expressions.json",
        "themes/future-gadget-lab.json",
    ]:
        loaded[jp] = json.loads((REPO / jp).read_text(encoding="utf-8"))

    plugin_ver = loaded["plugin.json"]["version"]
    ve_ver = loaded["assets/voice-expressions.json"]["version"]
    assert plugin_ver == ve_ver, f"Version mismatch: plugin={plugin_ver} vs voice-expressions={ve_ver}"

    # Verify cross-platform Python launcher hygiene (never hardcode /usr/bin/python3)
    mcp_cmd = loaded["mcp_config.json"]["mcpServers"]["amadeus"]["command"]
    assert mcp_cmd == "python3", f"mcp_config.json must use portable 'python3', found: {mcp_cmd!r}"
    hooks_raw = (REPO / "hooks.json").read_text(encoding="utf-8")
    assert "/usr/bin/python3" not in hooks_raw, "hooks.json must not hardcode /usr/bin/python3"
    assert "python3 ./hooks/amadeus-hook.py" in hooks_raw, "hooks.json missing portable python3 hook command"

    print(f"[OK] Python syntax, JSON configs & portable launcher (version={plugin_ver})")
    return loaded["assets/voice-expressions.json"], plugin_ver


def check_app_and_assets(ve_cfg: dict) -> None:
    app_path = REPO / "assets" / "amadeus-app.html"
    size_bytes = app_path.stat().st_size
    assert size_bytes <= MAX_HTML_BYTES, f"amadeus-app.html exceeds 10 MiB: {size_bytes}"
    html_text = app_path.read_text(encoding="utf-8")

    # Verify VOICE_EXPRESSION_CONFIG in HTML matches assets/voice-expressions.json voices
    m = re.search(r"const VOICE_EXPRESSION_CONFIG = (\{.*?\});", html_text)
    assert m, "Missing VOICE_EXPRESSION_CONFIG inside assets/amadeus-app.html"
    inline_cfg = json.loads(m.group(1))
    disk_voices = set(ve_cfg["voices"].keys())
    inline_voices = set(inline_cfg["voices"].keys())
    assert disk_voices == inline_voices, (
        f"Voice config mismatch: disk-only={disk_voices - inline_voices}, "
        f"html-only={inline_voices - disk_voices}"
    )
    assert len(disk_voices) == 56, f"Expected 56 unique voices, found {len(disk_voices)}"

    # Verify English subtitle parity for all 56 voices in modular src/js/01_config.js
    cfg_js = (REPO / "src" / "js" / "01_config.js").read_text(encoding="utf-8")
    m_en = re.search(r"const VOICE_LINES_EN = \{([\s\S]*?)\};", cfg_js)
    assert m_en, "Missing VOICE_LINES_EN inside src/js/01_config.js"
    en_keys = set(re.findall(r"^\s*([a-z0-9_]+)\s*:", m_en.group(1), re.M))
    assert en_keys == disk_voices, f"VOICE_LINES_EN mismatch: missing={disk_voices - en_keys}, extra={en_keys - disk_voices}"

    # Guard against re-inlining the 05:12 Prologue or duplicate PNG logo into the HTML bundle
    assert "{{B64:assets/amadeus-prologue.m4a}}" not in cfg_js, "Prologue must load lazily via MCP get_prologue, not inline B64"
    assert not (REPO / "src" / "sprites" / "ui" / "brandLogo.png").exists(), "Duplicate brandLogo.png should not exist; reuse AMADEUS_OFFICIAL_LOGO"
    assert size_bytes < int(6.5 * 1024 * 1024), (
        f"amadeus-app.html exceeded lean target 6.5 MiB ({size_bytes / (1024 * 1024):.2f} MiB). "
        "Keep heavy media lazy-loaded via MCP."
    )

    for key, meta in ve_cfg["voices"].items():
        fp = REPO / meta["file"]
        assert fp.is_file(), f"Missing audio asset for voice '{key}': {fp}"

    for required in [
        "assets/amadeus-prologue.m4a",
        "assets/amadeus-logo-official.webp",
        "assets/reinit-archive.webp",
        "src/sprites/front/fEyeLookL.webp",
        "src/sprites/front/fEyeLookR.webp",
    ]:
        assert (REPO / required).is_file(), f"Missing required asset: {required}"

    # Verify cross-platform installer & uninstaller scripts stay in sync (macOS/Linux + Windows)
    sh_text = (REPO / "install.sh").read_text(encoding="utf-8")
    ps1_text = (REPO / "install.ps1").read_text(encoding="utf-8")
    un_sh_path = REPO / "uninstall.sh"
    un_ps1_path = REPO / "uninstall.ps1"
    assert un_sh_path.is_file() and un_ps1_path.is_file(), "Missing uninstall.sh or uninstall.ps1"
    un_sh_text = un_sh_path.read_text(encoding="utf-8")
    un_ps1_text = un_ps1_path.read_text(encoding="utf-8")
    expected_items = ["plugin.json", "mcp_config.json", "hooks.json", "assets", "bin", "hooks", "skills", "themes"]
    for item in expected_items:
        assert item in sh_text and item in ps1_text, f"Installer missing '{item}'"
    assert ".gemini/config/plugins/steins-gate" in un_sh_text, "uninstall.sh missing target plugin directory"
    assert r".gemini\config\plugins\steins-gate" in un_ps1_text, "uninstall.ps1 missing target plugin directory"
    assert ".gitattributes" and (REPO / ".gitattributes").is_file(), "Missing .gitattributes for cross-OS LF parity"

    print(f"[OK] App & Assets: amadeus-app.html = {size_bytes / (1024 * 1024):.2f} MiB (< 10 MiB), 56/56 voices matched")


def check_docs_and_licenses(plugin_ver: str) -> None:
    md_files = [
        "README.md",
        "README.en.md",
        "CONTRIBUTING.md",
        "CODE_OF_CONDUCT.md",
        "SECURITY.md",
        "NOTICE.md",
        "CHANGELOG.md",
        "docs/SCIENTIFIC_ARCHITECTURE.md",
        "skills/amadeus/SKILL.md",
    ]

    # Guard living docs (excluding historical CHANGELOG.md) against stale metrics & version drift
    stale_patterns = [
        r"\b44\s*(?:giọng|voices|thoại|tệp|câu|unique|total|_Clips|/44)\b",
        r"\b7\.1[\s_]MiB\b",
        r"\b8\.22[\s_]MiB\b",
        r"\b12[.,]16[\s_]MiB\b",
    ]
    living_docs = [
        "README.md",
        "README.en.md",
        "CONTRIBUTING.md",
        "CODE_OF_CONDUCT.md",
        "SECURITY.md",
        "docs/SCIENTIFIC_ARCHITECTURE.md",
        "skills/amadeus/SKILL.md",
    ]
    for rel in living_docs:
        txt = (REPO / rel).read_text(encoding="utf-8")
        assert f"v{plugin_ver}" in txt, f"{rel} missing current release version v{plugin_ver}"
        for pat in stale_patterns:
            m = re.search(pat, txt, re.I)
            assert not m, f"{rel} contains stale metric '{m.group(0)}' (pattern={pat})"

    headings: dict[str, set[str]] = {}
    for rel in md_files:
        p = REPO / rel
        assert p.is_file(), f"Missing markdown document: {rel}"
        lines = p.read_text(encoding="utf-8").splitlines()
        hs: set[str] = set()
        for ln in lines:
            m = re.match(r"^#{1,6}\s+(.*)$", ln)
            if m:
                hs.add(slugify_github(m.group(1)))
        headings[rel] = hs

    for rel in md_files:
        p = REPO / rel
        lines = p.read_text(encoding="utf-8").splitlines()
        in_mermaid = False
        for idx, ln in enumerate(lines, 1):
            for target in re.findall(r"\]\(([^)]+)\)", ln):
                if target.startswith(("http://", "https://")):
                    continue
                file_part, _, frag = target.partition("#")
                if file_part:
                    resolved = (p.parent / file_part).resolve()
                    assert resolved.exists(), f"{rel}:{idx} missing link target {target} -> {resolved}"
                    target_rel = resolved.relative_to(REPO).as_posix()
                else:
                    target_rel = rel
                if frag and target_rel in headings:
                    assert frag in headings[target_rel], f"{rel}:{idx} missing anchor #{frag} in {target_rel}"
            for src in re.findall(r'<img[^>]+src="([^"]+)"', ln):
                if not src.startswith(("http://", "https://")):
                    resolved = (p.parent / src).resolve()
                    assert resolved.exists(), f"{rel}:{idx} missing img src {src} -> {resolved}"

            stripped = ln.strip()
            if stripped == "```mermaid":
                assert not in_mermaid, f"{rel}:{idx} nested mermaid block"
                in_mermaid = True
            elif stripped == "```" and in_mermaid:
                in_mermaid = False
            elif in_mermaid:
                assert not re.search(r"<[a-zA-Z/][^>]*>", ln), f"{rel}:{idx} raw HTML inside mermaid: {ln}"

        assert not in_mermaid, f"{rel} has unclosed mermaid fence"

    lic = (REPO / "LICENSE").read_text(encoding="utf-8")
    lic_content = (REPO / "LICENSE-CONTENT").read_text(encoding="utf-8")
    coc = (REPO / "CODE_OF_CONDUCT.md").read_text(encoding="utf-8")
    sec = (REPO / "SECURITY.md").read_text(encoding="utf-8")
    assert lic.startswith("# PolyForm Noncommercial License 1.0.0"), "LICENSE must start cleanly with PolyForm header"
    assert "Required Notice: Copyright (c) 2026 @quochoangngo911-dev" in lic
    assert "CC-BY-NC-4.0" in lic_content and "@quochoangngo911-dev" in lic_content
    assert "quochoangngo911-dev" in coc and "chúng tôi" not in coc.lower()
    assert "quochoangngo911-dev" in sec and "security/advisories/new" in sec and "chúng tôi" not in sec.lower()

    print(f"[OK] Docs & Licenses: {len(md_files)} Markdown files, all links/anchors/Mermaid & license headers valid")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ve_cfg, plugin_ver = check_python_and_json()
    check_app_and_assets(ve_cfg)
    check_docs_and_licenses(plugin_ver)
    print("[PASS] All Amadeus repository verification checks succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
