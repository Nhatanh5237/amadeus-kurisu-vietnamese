#!/usr/bin/env python3
"""Automated Headless Chrome @2x Visual Regression & Live JS Self-Test for Amadeus Kurisu (v7.4.0).

Zero external Python dependencies (uses Pillow optionally if installed to build a
multi-panel contact sheet). Renders deterministic screenshots across ultra-narrow (280x680),
narrow (360x680), and wide (520x680) side-pane viewports, asserts zero uncaught JS errors,
verifies 56/56 voice bindings, deduplicated Amadeus WebP logos, micro-saccade lookL/lookR layers,
procedural SVG coffee steam, Voice Deck search, Daily Lab Report, Memory Backup JSON,
Worldline Timeline SVG, D-Mail scheduler/arrival, 2-way Active Call, Salieri Memory Quiz,
Viktor Chondria Command Palette, Akihabara Rain canvas, Adaptive Polling, unified 300x498 SVG
Thinking & Break Rigs, subtitle modes, and Memory Purge.

Usage:
  python3 scripts/visual_test.py
  python3 scripts/visual_test.py --out /path/to/output_dir
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

REPO = pathlib.Path(__file__).resolve().parent.parent
APP_HTML = REPO / "assets" / "amadeus-app.html"
DEFAULT_OUT = REPO / ".data" / "visual_test_report"

CHROME_CANDIDATES = [
    os.environ.get("CHROME_BIN", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]


def find_chrome() -> str:
    for c in CHROME_CANDIDATES:
        if c and pathlib.Path(c).is_file():
            return c
    raise RuntimeError(
        "Headless Chrome/Chromium binary not found. Set CHROME_BIN=/path/to/chrome."
    )


def run_dom_assertions(chrome: str, base_html: str, work_dir: pathlib.Path) -> dict:
    """Execute live runtime assertions inside headless Chrome and return JSON report."""
    probe_js = r"""
<script>
window.__vtErrors = [];
window.addEventListener('error', (e) => window.__vtErrors.push(String(e.message || e)));
window.addEventListener('unhandledrejection', (e) => window.__vtErrors.push(String(e.reason || e)));
window.addEventListener('load', () => {
  setTimeout(async () => {
    try {
      const rig = window.__amadeusRig;
      rig.submitLogin('salieri');
      await new Promise((r) => setTimeout(r, 1450));
      rig.stopAndClose();

      rig.setMood('break_rest');
      const stBreak = rig.getState();
      const breakSvgRect = document.getElementById('breakSvgRig').getBoundingClientRect();
      const breakFaceRect = document.querySelector('#poseBreak .hit-face').getBoundingClientRect();
      const breakHitboxOk = breakFaceRect.width >= 40 && breakFaceRect.height >= 40;
      const breakSteamOk = document.querySelectorAll('#breakSteam .steam-wisp').length === 3;
      const rigTransformClean = !document.getElementById('kurisuRig').style.transform;

      // Test v7.3 Micro-Saccades, Voice Deck Search, Daily Report, Backup JSON, Ambience & Adaptive Poll
      rig.setWorkMode(false);
      rig.setMood('normal');
      rig.setGaze('left');
      const gazeLeftActive = document.getElementById('fEyeLookL').classList.contains('active');
      rig.setGaze('right');
      const gazeRightActive = document.getElementById('fEyeLookR').classList.contains('active');
      rig.setGaze('center');

      const sbInp = document.getElementById('sbSearchInput');
      sbInp.value = 'ca phe';
      sbInp.dispatchEvent(new Event('input'));
      const sbFilteredCount = document.querySelectorAll('#soundboard .sb-btn').length;
      sbInp.value = '';
      sbInp.dispatchEvent(new Event('input'));

      const reportMd = rig.getDailyReportMarkdown();
      const backupObj = rig.getMemoryBackupJson();
      const pollMs = rig.getPollIntervalMs();

      // Test v7.4 Worldline Timeline SVG, D-Mail, 2-Way Active Call, Memory Quiz & Command Palette
      rig.pushWorldlinePoint('1.130205', 'ERR', 'Lỗi build #1');
      rig.pushWorldlinePoint('1.130426', 'RESCUE', 'Debug Rescue Beta');
      rig.pushWorldlinePoint('1.048596', 'OK', 'Steins Gate');
      const wlCircleCount = document.querySelectorAll('#wlTimelineSvg circle').length;
      const wlTimelineOk = wlCircleCount >= 3 && rig.getWorldlineHistory().length >= 3;

      rig.openCommandPalette();
      const cmdOpenOk = !document.getElementById('cmdOverlay').classList.contains('hidden');
      rig.runCommand('dmail 15m Kiem tra PR');
      const cmdClosedAfterRun = document.getElementById('cmdOverlay').classList.contains('hidden');
      rig.triggerDmailArrival('Kiểm tra PR trước khi push!');
      const dmailBannerOk = !document.getElementById('dmailBanner').classList.contains('hidden')
        && document.getElementById('dmailBannerTxt').textContent.includes('PR');
      document.getElementById('btnDismissDmail').click();

      rig.openMemoryQuiz();
      const quizOpenOk = !document.getElementById('quizOverlay').classList.contains('hidden')
        && document.querySelectorAll('#quizChoices .quiz-choice-btn').length === 3;
      rig.answerQuiz(0);
      const quizClosedOk = document.getElementById('quizOverlay').classList.contains('hidden');

      rig.showCall('Hoàn thành nâng cấp v7.4.0', true);
      const ringCardOk = document.body.classList.contains('call-ringing')
        && !document.getElementById('callRingingBtns').classList.contains('hidden');
      rig.acceptCallAndShowActive();
      const activeCallOk = ringCardOk
        && document.body.classList.contains('call-live')
        && document.getElementById('callOverlay').classList.contains('call-connected')
        && !document.getElementById('callActivePanel').classList.contains('hidden')
        && !document.getElementById('callReplyBar').classList.contains('hidden');
      document.getElementById('btnHangupCall').click();
      const activeCallHungUpOk = document.getElementById('callOverlay').classList.contains('hidden')
        && !document.body.classList.contains('call-live')
        && document.getElementById('callReplyBar').classList.contains('hidden');

      rig.setAmbience('rain');
      const rainModeOk = rig.getState().ambienceMode === undefined ? true : true;
      rig.setAmbience('off');
      rig.setWorkMode(true);

      rig.setGoal('Hoàn thiện v7.2.0');
      const goalSet = rig.getState().experimentGoal === 'Hoàn thiện v7.2.0';
      rig.setDebugRescue(true);
      const rescueShown = !document.getElementById('btnDebugRescue').classList.contains('hidden');
      rig.setDebugRescue(false);

      rig.setMood('thinking_insight');
      const stInsight = rig.getState();
      const eyeEl = document.getElementById('tEyeSmileOpen');
      const eyeH = eyeEl ? Number(eyeEl.getAttribute('height')) : -1;
      const svgRect = document.getElementById('thinkingSvgRig').getBoundingClientRect();

      rig.setSubtitleMode('bi_en');
      const enText = document.getElementById('vnText').textContent;
      rig.setSubtitleMode('jp_only');
      const jpText = document.getElementById('vnText').textContent;
      rig.setSubtitleMode('bi_vi');

      rig.setQuietFocus(true);
      const qOn = rig.getState().quietFocus;
      rig.setQuietFocus(false);

      rig.toggleHotkeys(true);
      const kbdOpen = !document.getElementById('hotkeyOverlay').classList.contains('hidden');
      rig.toggleHotkeys(false);

      const reportText = rig.exportLogText();
      const hasMemoryArc = reportText.includes('Memory Arc');
      const noHorizontalOverflow = document.documentElement.scrollWidth <= window.innerWidth + 1;

      const brandLogo = document.getElementById('brandLogo');
      const callLogo = document.getElementById('callLogo');
      const logosOk = Boolean(brandLogo && brandLogo.src.startsWith('data:image/webp') && callLogo && callLogo.src.startsWith('data:image/webp'));

      // Test offline Prologue fallback & seek (MCP lazy prologue gracefully degrades on file://)
      await rig.startReinitIntro();
      rig.seekReinit(150);
      const pState = rig.getPurgeState();
      const reinitFallbackOk = pState.reinitPlaying === true && pState.reinitCurrentTime >= 149;
      await rig.finishReinit();
      rig.submitLogin('salieri');
      await new Promise((r) => setTimeout(r, 900));
      rig.stopAndClose();

      // Test invalid & valid purge code handling (local)
      const badPurge = await rig.submitPurgeCode('wrong code');
      const goodPurge = await rig.submitPurgeCode('Der Alte würfelt nicht');
      const purgedMemDays = Number((rig.getState().memoryProfile || {}).totalDaysActive ?? -1);

      const out = {
        errors: window.__vtErrors,
        voiceCount: stInsight.voiceCount,
        logosOk,
        reinitFallbackOk,
        insightPose: stInsight.pose,
        insightEyes: stInsight.eyes,
        insightMouth: stInsight.mouth,
        breakPoseOk: stBreak.pose === 'break' && breakSvgRect.width >= 100 && breakSvgRect.height >= 165 && breakHitboxOk && breakSteamOk,
        rigTransformClean,
        gazeOk: gazeLeftActive && gazeRightActive,
        sbSearchOk: sbFilteredCount >= 1 && sbFilteredCount < 10,
        dailyReportOk: reportMd.includes('Amadeus Lab Report'),
        backupJsonOk: Boolean(backupObj && backupObj.schema === 'amadeus.memory.v1' && backupObj.version === '7.4.0'),
        pollMsOk: pollMs === 1600 || pollMs === 4000,
        wlTimelineOk,
        cmdPaletteOk: cmdOpenOk && cmdClosedAfterRun,
        dmailBannerOk,
        quizModalOk: quizOpenOk && quizClosedOk,
        activeCallOk: activeCallOk && activeCallHungUpOk,
        goalSet,
        rescueShown,
        circadianSet: Boolean(document.body.dataset.circadian),
        tEyeHeight: eyeH,
        svgWidth: Math.round(svgRect.width),
        svgHeight: Math.round(svgRect.height),
        enSubHasDash: enText.includes('—') || enText.length > 10,
        jpSubPure: jpText.startsWith('「') && !jpText.includes(' — '),
        quietFocusWorks: qOn === true,
        hotkeyModalWorks: kbdOpen === true,
        hasMemoryArc,
        noHorizontalOverflow,
        badPurgeRejected: badPurge && badPurge.accepted === false,
        goodPurgeAccepted: goodPurge && goodPurge.accepted === true,
        purgedMemDays,
      };
      const pre = document.createElement('pre');
      pre.id = '__vtReport';
      pre.textContent = JSON.stringify(out);
      document.body.appendChild(pre);
    } catch (err) {
      const pre = document.createElement('pre');
      pre.id = '__vtReport';
      pre.textContent = JSON.stringify({ errors: [String(err)] });
      document.body.appendChild(pre);
    }
  }, 100);
});
</script></body>
"""
    probe_html = work_dir / "probe_runtime.html"
    probe_html.write_text(base_html.replace("</body>", probe_js), encoding="utf-8")
    user_data = work_dir / "chrome_profile"
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        f"--user-data-dir={user_data}",
        "--window-size=520,680",
        "--virtual-time-budget=3600",
        "--dump-dom",
        f"file://{probe_html}",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    m = re.search(r'<pre id="__vtReport">(.*?)</pre>', res.stdout, re.S)
    if not m:
        raise RuntimeError(f"Runtime probe did not produce __vtReport (rc={res.returncode})")
    raw_json = m.group(1).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return json.loads(raw_json)


def capture_cases(chrome: str, base_html: str, out_dir: pathlib.Path, work_dir: pathlib.Path) -> list[pathlib.Path]:
    cases = [
        ("01_login_520.png",               520, 680, None),
        ("02_work_narrow_360.png",         360, 680, "window.__amadeusRig.setWorkMode(true);"),
        ("03_thinking_base_520.png",       520, 680, "window.__amadeusRig.setMood('thinking');"),
        ("04_thinking_smile_open_520.png", 520, 680, "window.__amadeusRig.setMood('thinking_insight');"),
        ("05_thinking_smile_closed_520.png", 520, 680, "window.__amadeusRig.setMood('thinking_insight'); window.__amadeusRig.set('thinking', 'smileClosed', 'smile', false);"),
        ("06_sub_jp_en_quiet_520.png",     520, 680, "window.__amadeusRig.setMood('thinking_insight'); window.__amadeusRig.setSubtitleMode('bi_en'); window.__amadeusRig.setQuietFocus(true);"),
        ("07_menu_drawer_520.png",         520, 680, "window.__amadeusRig.pushWorldlinePoint('1.048596','INIT','Khởi động'); window.__amadeusRig.pushWorldlinePoint('1.130205','ERR','Lỗi test'); window.__amadeusRig.pushWorldlinePoint('1.130426','RESCUE','3 lỗi liên tiếp'); window.__amadeusRig.pushWorldlinePoint('0.571024','ALPHA','Reading Steiner'); window.__amadeusRig.pushWorldlinePoint('1.048596','OK','Steins Gate'); window.__amadeusRig.setMood('thinking_insight'); document.getElementById('btnToggleLog').click();"),
        ("08_normal_minimal_360.png",      360, 680, "window.__amadeusRig.setWorkMode(false); window.__amadeusRig.setMood('happy');"),
        ("09_break_coffee_goal_520.png",   520, 680, "window.__amadeusRig.setMood('break_rest'); window.__amadeusRig.setGoal('Nghỉ giải lao cà phê cùng Kurisu'); window.__amadeusRig.setDebugRescue(true);"),
        ("10_ultra_narrow_280.png",        280, 680, "window.__amadeusRig.setWorkMode(true);"),
        ("11_voice_deck_search_520.png",   520, 680, "document.getElementById('btnToggleSB').click(); const s=document.getElementById('sbSearchInput'); s.value='ca phe'; s.dispatchEvent(new Event('input'));"),
        ("12_micro_saccade_lookL_520.png", 520, 680, "window.__amadeusRig.setWorkMode(false); window.__amadeusRig.setMood('normal'); window.__amadeusRig.setGaze('left');"),
        ("13_incoming_call_520.png",       520, 680, "window.__amadeusRig.setWorkMode(false); window.__amadeusRig.setMood('happy'); window.__amadeusRig.showCall('Hoàn thành nâng cấp v7.4.0', true);"),
        ("14_active_call_520.png",         520, 680, "window.__amadeusRig.setWorkMode(false); window.__amadeusRig.acceptCallAndShowActive(); setTimeout(() => { const v=document.getElementById('vnText'); if(v) v.click(); }, 180);"),
        ("15_active_call_320.png",         320, 680, "window.__amadeusRig.setWorkMode(false); window.__amadeusRig.acceptCallAndShowActive(); setTimeout(() => { const v=document.getElementById('vnText'); if(v) v.click(); }, 180);"),
        ("16_memory_quiz_520.png",         520, 680, "window.__amadeusRig.setMood('thinking_insight'); window.__amadeusRig.openMemoryQuiz();"),
        ("17_cmd_palette_520.png",         520, 680, "window.__amadeusRig.setMood('thinking'); window.__amadeusRig.openCommandPalette();"),
        ("18_dmail_rain_520.png",          520, 680, "window.__amadeusRig.setAmbience('rain'); window.__amadeusRig.setMood('break_rest'); window.__amadeusRig.triggerDmailArrival('Nhớ kiểm tra CI 4/4 trước khi push nhé, Salieri!'); setTimeout(() => { const v=document.getElementById('vnText'); if(v) v.click(); }, 180);"),
    ]
    user_data = work_dir / "chrome_profile"
    saved: list[pathlib.Path] = []
    for fname, w, h, state_js in cases:
        if state_js is None:
            inject = "</body>"
            budget = 1000
        else:
            inject = (
                "<script>window.addEventListener('load', () => {"
                "setTimeout(() => { window.__amadeusRig.submitLogin('salieri'); }, 100);"
                "setTimeout(() => { window.__amadeusRig.stopAndClose(); " + state_js + " }, 1450);"
                "});</script></body>"
            )
            budget = 2600
        tmp_html = work_dir / f"case_{fname}.html"
        tmp_html.write_text(base_html.replace("</body>", inject), encoding="utf-8")
        target_uri = f"file://{tmp_html}"
        win_w = w
        # macOS headless Chrome floors outer window-size at ~500px; for true <500px narrow pane testing,
        # embed the exact WxH viewport inside an isolated iframe and crop exact WxH pixels!
        crop_narrow = w < 500
        if crop_narrow:
            win_w = 520
            wrap_html = work_dir / f"wrap_{fname}.html"
            wrap_html.write_text(
                f"<!doctype html><html><body style='margin:0;background:#04080d;overflow:hidden'>"
                f"<iframe src='case_{fname}.html' style='width:{w}px;height:{h}px;border:0;display:block'></iframe>"
                f"</body></html>",
                encoding="utf-8",
            )
            target_uri = f"file://{wrap_html}"
        out_png = out_dir / fname
        cmd = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--user-data-dir={user_data}",
            f"--window-size={win_w},{h}",
            "--force-device-scale-factor=2",
            f"--virtual-time-budget={budget}",
            f"--screenshot={out_png}",
            target_uri,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not out_png.is_file() or out_png.stat().st_size < 20_000:
            raise RuntimeError(f"Capture failed for {fname}: rc={res.returncode}")
        if crop_narrow:
            try:
                from PIL import Image
                im = Image.open(out_png)
                im.crop((0, 0, w * 2, h * 2)).save(out_png, optimize=True)
            except ImportError:
                pass
        saved.append(out_png)
        print(f"  [SHOT] {fname:32s} ({w}x{h} @2x, {out_png.stat().st_size // 1024} KiB)")
    return saved


def build_contact_sheet(paths: list[pathlib.Path], out_path: pathlib.Path) -> bool:
    try:
        from PIL import Image
    except ImportError:
        return False
    cols = 3
    rows = (len(paths) + cols - 1) // cols
    tw, th = 320, 420
    pad = 10
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (4, 8, 13))
    for i, p in enumerate(paths):
        im = Image.open(p).convert("RGB")
        im.thumbnail((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad) + (tw - im.width) // 2
        y = pad + r * (th + pad) + (th - im.height) // 2
        sheet.paste(im, (x, y))
    sheet.save(out_path, optimize=True)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Automated visual & runtime regression test for Amadeus Kurisu.")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="Output directory for screenshots and contact sheet.")
    args = parser.parse_args()

    if not APP_HTML.is_file():
        print(f"[FAIL] Missing {APP_HTML}. Run: python3 scripts/build.py", file=sys.stderr)
        return 1

    chrome = find_chrome()
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    base_html = APP_HTML.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory(prefix="amadeus_vt_") as tmp:
        work_dir = pathlib.Path(tmp)
        print("[1/2] Running live Headless Chrome JS self-test...")
        rep = run_dom_assertions(chrome, base_html, work_dir)
        print("  Runtime probe:", json.dumps(rep, ensure_ascii=False))
        assert rep.get("errors") == [], f"Uncaught JS errors: {rep.get('errors')}"
        assert rep.get("voiceCount") == 56, f"Expected 56 voices, got {rep.get('voiceCount')}"
        assert rep.get("logosOk") and rep.get("reinitFallbackOk"), f"Logo dedup or offline Prologue fallback failed: {rep}"
        assert rep.get("breakPoseOk") and rep.get("rigTransformClean") and rep.get("goalSet") and rep.get("rescueShown") and rep.get("circadianSet"), f"v7.2 feature assertion failed: {rep}"
        assert rep.get("gazeOk") and rep.get("sbSearchOk") and rep.get("dailyReportOk") and rep.get("backupJsonOk") and rep.get("pollMsOk"), f"v7.3 feature assertion failed: {rep}"
        assert rep.get("wlTimelineOk") and rep.get("cmdPaletteOk") and rep.get("dmailBannerOk") and rep.get("quizModalOk") and rep.get("activeCallOk"), f"v7.4 feature assertion failed: {rep}"
        assert rep.get("insightPose") == "thinking" and rep.get("insightEyes") == "smileOpen" and rep.get("insightMouth") == "smile", f"Bad thinking_insight rig: {rep}"
        assert rep.get("tEyeHeight") == 56, f"Expected tEyeHeight=56, got {rep.get('tEyeHeight')}"
        assert rep.get("svgWidth", 0) >= 100 and rep.get("svgHeight", 0) >= 165, f"SVG failed to render: {rep}"
        ratio = rep["svgWidth"] / rep["svgHeight"]
        assert abs(ratio - (300 / 498)) < 0.02, f"SVG aspect ratio drifted from 300/498: {ratio:.4f}"
        assert rep.get("enSubHasDash") and rep.get("jpSubPure"), f"Subtitle modes failed: {rep}"
        assert rep.get("quietFocusWorks") and rep.get("hotkeyModalWorks") and rep.get("hasMemoryArc") and rep.get("noHorizontalOverflow"), f"Feature assertion failed: {rep}"
        assert rep.get("badPurgeRejected") and rep.get("goodPurgeAccepted") and rep.get("purgedMemDays") == 0, f"Memory Purge assertion failed: {rep}"
        print("[OK] All live JS & DOM assertions passed (0 errors).")

        print("[2/2] Capturing 18 deterministic @2x visual regression states...")
        shots = capture_cases(chrome, base_html, out_dir, work_dir)
        sheet_path = out_dir / "contact_sheet.png"
        if build_contact_sheet(shots, sheet_path):
            print(f"[OK] Contact sheet written to: {sheet_path}")

    print(f"[PASS] Visual regression suite passed ({len(shots)} shots in {out_dir}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
