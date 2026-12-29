#!/usr/bin/env python3
"""Zero-dependency runtime unit test suite for Amadeus MCP Server & Lifecycle Hooks (v7.4.0).

Runs identically on macOS, Linux, and Windows (Python 3.9+ standard library only).
Verifies:
  1. JSON-RPC initialize, tools/list v7.4.0 schema & 56-voice enum
  2. Single-Consumer Lease arbitration across competing panes (zero overlap)
  3. On-demand lazy get_prologue binary parity (ftypM4A)
  4. Salieri Memory Backup export/import validation & clamping
  5. Der Alte würfelt nicht (NFKD umlaut + ASCII) purge & reinit isolation
  6. Hook file-context detection, PreInvocation dedup & 3-Error Debug Rescue
  7. 90-Minute Burnout Guard -> automatic Coffee Break transition
  8. Quiet Focus high-signal filtering & Git push Worldline convergence
  9. D-Mail scheduler lifecycle & Worldline History ring buffer + purge reset
"""

from __future__ import annotations

import base64
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
SRV = REPO / "bin" / "amadeus-mcp-server.py"
HOOK = REPO / "hooks" / "amadeus-hook.py"


def run_mcp(data_dir: pathlib.Path, requests: list[dict]) -> list[dict]:
    payload = "\n".join(json.dumps(r, ensure_ascii=False) for r in requests) + "\n"
    proc = subprocess.run(
        [sys.executable, str(SRV), "--plugin_root", str(REPO), "--data_dir", str(data_dir)],
        input=payload,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
        timeout=15,
    )
    return [json.loads(ln) for ln in proc.stdout.splitlines() if ln.strip()]


def run_hook(data_dir: pathlib.Path, event_payload: dict) -> dict:
    env = dict(os.environ)
    env["PLUGIN_ROOT"] = str(REPO)
    env["PLUGIN_DATA"] = str(data_dir)
    proc = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(event_payload, ensure_ascii=False),
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=True,
        timeout=10,
    )
    assert proc.stdout.strip() == "{}", f"Unexpected hook stdout: {proc.stdout!r}"
    state_file = data_dir / "amadeus_state.json"
    return json.loads(state_file.read_text(encoding="utf-8")) if state_file.is_file() else {}


class AmadeusRuntimeTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="amadeus_unit_")
        self.data_dir = pathlib.Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_01_initialize_and_tools_list(self) -> None:
        replies = run_mcp(self.data_dir, [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        ])
        self.assertEqual(replies[0]["result"]["serverInfo"]["version"], "7.4.0")
        tools = {t["name"]: t for t in replies[1]["result"]["tools"]}
        self.assertIn("open_amadeus", tools)
        self.assertIn("amadeus_react", tools)
        self.assertIn("amadeus_sync", tools)
        self.assertEqual(len(tools["amadeus_react"]["inputSchema"]["properties"]["voice"]["enum"]), 56)
        actions = set(tools["amadeus_sync"]["inputSchema"]["properties"]["action"]["enum"])
        for req_action in (
            "get_prologue", "export_memory", "import_memory",
            "purge_memory", "reinit_system",
            "schedule_dmail", "deliver_dmail", "clear_dmails",
        ):
            self.assertIn(req_action, actions)

    def test_02_single_consumer_lease(self) -> None:
        replies = run_mcp(self.data_dir, [
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                "name": "amadeus_react",
                "arguments": {"mood": "thinking", "message": "Testing lease", "voice": "work_hypothesis"},
            }},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
                "name": "amadeus_sync",
                "arguments": {"action": "poll", "clientId": "paneA", "isActiveView": True, "hasFocus": True},
            }},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
                "name": "amadeus_sync",
                "arguments": {"action": "poll", "clientId": "paneB", "isActiveView": True, "hasFocus": False},
            }},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {
                "name": "amadeus_sync",
                "arguments": {"action": "poll", "clientId": "paneA", "isActiveView": True, "hasFocus": True},
            }},
        ])
        sc_a1 = replies[1]["result"]["structuredContent"]
        sc_b = replies[2]["result"]["structuredContent"]
        sc_a2 = replies[3]["result"]["structuredContent"]
        self.assertTrue(sc_a1["_canPlayVoice"], "Focused owner paneA must claim voice nonce")
        self.assertFalse(sc_b["_canPlayVoice"], "Background paneB must NOT double-play voice")
        self.assertFalse(sc_a2["_canPlayVoice"], "Already-claimed voice nonce must NOT replay")

    def test_03_lazy_prologue_binary_parity(self) -> None:
        expected = (REPO / "assets" / "amadeus-prologue.m4a").read_bytes()
        replies = run_mcp(self.data_dir, [
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                "name": "amadeus_sync",
                "arguments": {"action": "get_prologue", "clientId": "unit_c"},
            }},
        ])
        sc = replies[0]["result"]["structuredContent"]
        decoded = base64.b64decode(sc["_prologueB64"])
        self.assertEqual(decoded, expected)
        self.assertIn(b"ftypM4A", decoded[:32])

    def test_04_memory_backup_and_restore(self) -> None:
        replies = run_mcp(self.data_dir, [
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                "name": "amadeus_sync", "arguments": {"action": "pomodoro_complete", "clientId": "c1"},
            }},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
                "name": "amadeus_sync", "arguments": {"action": "export_memory", "clientId": "c1"},
            }},
        ])
        bk = replies[1]["result"]["structuredContent"]["_memoryBackup"]
        self.assertEqual(bk["schema"], "amadeus.memory.v1")
        self.assertEqual(bk["pomodoroCount"], 1)

        # Mutate backup to simulate restoring historical Salieri memory onto a fresh directory
        bk["memoryProfile"]["totalDaysActive"] = 14
        bk["memoryProfile"]["totalBugsSquashed"] = 42
        bk["dailyStats"]["streakDays"] = 7

        replies2 = run_mcp(self.data_dir, [
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
                "name": "amadeus_sync", "arguments": {"action": "import_memory", "backup": {"schema": "wrong"}},
            }},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {
                "name": "amadeus_sync", "arguments": {"action": "import_memory", "backup": bk},
            }},
        ])
        self.assertFalse(replies2[0]["result"]["structuredContent"]["_importAccepted"])
        sc_ok = replies2[1]["result"]["structuredContent"]
        self.assertTrue(sc_ok["_importAccepted"])
        self.assertEqual(sc_ok["memoryProfile"]["totalDaysActive"], 14)
        self.assertEqual(sc_ok["memoryProfile"]["totalBugsSquashed"], 42)
        self.assertEqual(sc_ok["dailyStats"]["streakDays"], 7)

    def test_05_purge_and_reinit_isolation(self) -> None:
        replies = run_mcp(self.data_dir, [
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                "name": "amadeus_sync", "arguments": {"action": "purge_memory", "code": "invalid"},
            }},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
                "name": "amadeus_sync", "arguments": {"action": "purge_memory", "code": "  Der Alte würfelt nicht  "},
            }},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
                "name": "amadeus_react", "arguments": {"mood": "happy", "message": "Should be ignored"},
            }},
        ])
        self.assertFalse(replies[0]["result"]["structuredContent"]["_purgeAccepted"])
        sc_p = replies[1]["result"]["structuredContent"]
        self.assertTrue(sc_p["_purgeAccepted"])
        self.assertTrue(sc_p["systemPurged"])
        self.assertEqual(sc_p["memoryProfile"]["totalDaysActive"], 0)
        self.assertIn("OFFLINE", replies[2]["result"]["content"][0]["text"])

        # Hook must remain completely silent while systemPurged is True
        st_after_hook = run_hook(self.data_dir, {"hookEventName": "PreInvocation", "prompt": "Hello?"})
        self.assertTrue(st_after_hook["systemPurged"])
        self.assertEqual(st_after_hook["worldline"], "0.000000")

        # Re-initialize back to Steins Gate 99.94%
        replies_re = run_mcp(self.data_dir, [
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {
                "name": "amadeus_sync", "arguments": {"action": "reinit_system", "clientId": "c1"},
            }},
        ])
        sc_re = replies_re[0]["result"]["structuredContent"]
        self.assertTrue(sc_re["_reinitComplete"])
        self.assertFalse(sc_re["systemPurged"])
        self.assertEqual(sc_re["worldline"], "1.048596")

    def test_06_hook_file_context_and_3error_rescue(self) -> None:
        st = run_hook(self.data_dir, {"hookEventName": "PreInvocation", "prompt": "Fix parser"})
        self.assertEqual(st["mood"], "thinking")
        st = run_hook(self.data_dir, {
            "hookEventName": "PreToolUse",
            "toolCall": {"name": "edit_file", "arguments": {"Path": "/repo/app/parser.py"}},
        })
        self.assertIn("Python", st["line"])

        # Trigger 3 consecutive errors -> Beta Divergence Drift 1.130426 + Debug Rescue!
        for _ in range(3):
            st = run_hook(self.data_dir, {
                "hookEventName": "PostToolUse",
                "toolCall": {"name": "run_command", "arguments": {"CommandLine": "pytest"}},
                "error": "AssertionError: failed test",
            })
        self.assertEqual(st["worldline"], "1.130426")
        self.assertTrue(st["debugRescueActive"])
        self.assertEqual(st["mood"], "thinking")

        # Clean build/test success -> converges back to Steins Gate 1.048596 & clears rescue!
        st = run_hook(self.data_dir, {
            "hookEventName": "PostToolUse",
            "toolCall": {"name": "run_command", "arguments": {"CommandLine": "pytest"}},
        })
        self.assertEqual(st["worldline"], "1.048596")
        self.assertFalse(st["debugRescueActive"])
        self.assertEqual(st["mood"], "thinking_insight")
        self.assertGreaterEqual(st["memoryProfile"]["totalBugsSquashed"], 1)

    def test_07_hook_90m_burnout_guard(self) -> None:
        # Initialize state and backdate continuousWorkStartAt by 95 minutes
        st = run_hook(self.data_dir, {"hookEventName": "SessionStart"})
        now = time.time()
        st["continuousWorkStartAt"] = now - (95 * 60)
        st["updatedAt"] = now - 60  # Active within last minute (not an idle break)
        st["lastBurnoutNudgeAt"] = 0.0
        st["lastAgentVoiceAt"] = 0.0
        (self.data_dir / "amadeus_state.json").write_text(json.dumps(st), encoding="utf-8")

        st2 = run_hook(self.data_dir, {"hookEventName": "Stop"})
        self.assertEqual(st2["mood"], "break_rest")
        self.assertIn(st2["voiceKey"], ("coffee_break", "hydrate_rest"))
        self.assertEqual(st2["continuousWorkStartAt"], 0.0)

    def test_08_hook_quiet_focus_and_git_push(self) -> None:
        run_mcp(self.data_dir, [
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                "name": "amadeus_sync", "arguments": {"action": "settings", "quietFocus": True},
            }},
        ])
        st = run_hook(self.data_dir, {
            "hookEventName": "PostToolUse",
            "toolCall": {"name": "run_command", "arguments": {"CommandLine": "git push origin main"}},
        })
        self.assertEqual(st["worldline"], "1.048596")
        self.assertEqual(st["voiceKey"], "git_push_done")

    def test_09_dmail_and_worldline_history(self) -> None:
        # 1. Schedule & deliver a D-Mail via MCP server
        deliver_at = time.time() + 900.0
        replies = run_mcp(self.data_dir, [
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                "name": "amadeus_sync",
                "arguments": {
                    "action": "schedule_dmail",
                    "clientId": "c1",
                    "dmailId": "dm-unit-1",
                    "dmailText": "Check v7.4 PR before merge",
                    "deliverAt": deliver_at,
                },
            }},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
                "name": "amadeus_sync",
                "arguments": {"action": "deliver_dmail", "clientId": "c1", "dmailId": "dm-unit-1"},
            }},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
                "name": "amadeus_sync",
                "arguments": {
                    "action": "schedule_dmail",
                    "clientId": "c1",
                    "dmailId": "dm-unit-2",
                    "dmailText": "Pending next session",
                    "deliverAt": 0,
                },
            }},
        ])
        sc_sched = replies[0]["result"]["structuredContent"]
        self.assertEqual(len(sc_sched["dmails"]), 1)
        self.assertEqual(sc_sched["dmails"][0]["id"], "dm-unit-1")
        sc_deliv = replies[1]["result"]["structuredContent"]
        self.assertEqual(len(sc_deliv["dmails"]), 0)
        sc_sched2 = replies[2]["result"]["structuredContent"]
        self.assertEqual(len(sc_sched2["dmails"]), 1)

        # 2. Trigger hook Beta error drift -> Steins Gate convergence and verify worldlineHistory
        st_err = run_hook(self.data_dir, {
            "hookEventName": "PostToolUse",
            "toolCall": {"name": "run_command", "arguments": {"CommandLine": "pytest"}},
            "error": "RuntimeError: drift test",
        })
        self.assertEqual(st_err["worldline"], "1.130205")
        st_ok = run_hook(self.data_dir, {
            "hookEventName": "PostToolUse",
            "toolCall": {"name": "run_command", "arguments": {"CommandLine": "pytest"}},
        })
        self.assertEqual(st_ok["worldline"], "1.048596")
        wls = [pt["wl"] for pt in st_ok.get("worldlineHistory", [])]
        self.assertIn("1.130205", wls)
        self.assertEqual(wls[-1], "1.048596")
        self.assertLessEqual(len(wls), 14)

        # 3. Purge clears both dmails and worldlineHistory down to 0.000000
        replies_p = run_mcp(self.data_dir, [
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {
                "name": "amadeus_sync",
                "arguments": {"action": "purge_memory", "code": "Der Alte wurfelt nicht"},
            }},
        ])
        sc_p = replies_p[0]["result"]["structuredContent"]
        self.assertEqual(sc_p["dmails"], [])
        self.assertEqual(len(sc_p["worldlineHistory"]), 1)
        self.assertEqual(sc_p["worldlineHistory"][0]["wl"], "0.000000")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(AmadeusRuntimeTests)
    res = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if res.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
