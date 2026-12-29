<div align="center">

<img src="docs/screenshots/theme-home-screen.png" alt="Amadeus Kurisu — Steins;Gate 0 Theme Banner" width="100%" />

# Amadeus Kurisu — Steins;Gate 0 (`English Overview`)

**High-Contrast UI Theme & Lifelike SEP-1865 MCP Companion App for Google Antigravity**

[![Tiếng Việt](https://img.shields.io/badge/Docs-Tiếng_Việt_(Main)-4cc2ff?style=flat-square)](README.md)
[![Version](https://img.shields.io/badge/version-v7.4.0-f08c2e?style=flat-square)](CHANGELOG.md)
[![Architecture](https://img.shields.io/badge/Scientific_Spec-Audio_·_Pixels_·_FSM-93a4b8?style=flat-square)](docs/SCIENTIFIC_ARCHITECTURE.md)
[![Code License](https://img.shields.io/badge/Code-PolyForm_Noncommercial_1.0.0-ff5c6c?style=flat-square)](LICENSE)
[![Content License](https://img.shields.io/badge/Docs_%26_Media-CC_BY--NC_4.0-f08c2e?style=flat-square)](LICENSE-CONTENT)

[Features](#highlights) · [Quick Install](#quick-installation) · [Shortcuts](#keyboard-shortcuts) · [Troubleshooting](#troubleshooting) · [Security](SECURITY.md) · [Licensing](#noncommercial-licensing--ip-attribution)

</div>

---

> Designed, engineered, and solely maintained by **[@quochoangngo911-dev](https://github.com/quochoangngo911-dev)** as a **100% non-commercial** tribute to *Steins;Gate 0*. See [README.md](README.md) for the complete Vietnamese showcase and screenshots.

## Highlights

- **Canonical *Steins;Gate 0* Auth & Recovery Lifecycle:** Features the classic Amadeus Login Gate (`USER ID: Salieri`, Viktor Chondria dossier covering Prof. Alexis Leskinen & Maho Hiyajo, pre-`28/07/2010` memory backup, `05:12` Prologue preview), Override Purge prompt (`Der Alte würfelt nicht` / `Der Alte wurfelt nicht`), `6`-beat Huke bittersweet farewell (`DeletionFX`), pure Logo standby, and a zero-overlap `4`-stage Memory Loader (`01 · Box 0 & 1 → 02 · Hippocampus → 03 · Core Rebuild → 04 · Amadeus`).
- **4 Full Retina `2×` Poses (`50` WebP `q96` Layers) + Bio-Natural Micro-Saccades & Procedural Steam:** Single-SVG `300×498` vector coordinate invariant (`0.0px` drift from `280px` ultra-narrow panes to `1440px` sidebars) across `Front` (`24` layers including `0px`-brow-locked `fEyeLookL/R` pointer/idle micro-saccades & `3` Raised-Cosine farewell layers), `Arms-Crossed` (`10` layers), `Thinking Duchenne` (`10` layers), and `Coffee Break` (`6` layers + `0-byte` procedural SVG coffee steam). Powered by unified damped spring physics, emotion-coupled breathing, `70ms` eye-before-voice reaction beat, `28s` emotional decay, short-term Mood Momentum, and Hold-to-Headpat.
- **56 Unique Japanese Voices + Adaptive Lab Audio & On-Demand MCP Prologue:** `56` unique `48 kbps` `32 kHz` mono AAC-LC `.m4a` clips (`LRU Cache = 10` + idle pre-warm `< 5ms`), formant-weighted (`280 Hz – 3.4 kHz`) lip-sync, optional **Amadeus Smartphone Call Filter (`CallFX`)**, **Night Soft-Volume (`70%` at `23:00–05:00`)**, **0-byte procedural Web Audio Focus Ambience** (Viktor Chondria Lab Hum / Akihabara Night Rain), voice-reactive stage aura, and lazy `05:12` stereo Prologue via MCP `get_prologue` (`0 B` in HTML!).
- **Steins;Gate 0 Living Terminal (`v7.4.0`):** Live **Worldline Timeline SVG** tracking coding convergence (`Beta 1.130205/1.130426 ↔ Alpha 0.571024 ↔ Steins Gate 1.048596` with golden convergence sweep & Beta drift pulse), **D-Mail Time-Leap Scheduler** (`15m / 30m / 1h / Next Session` with Reading Steiner arrival banner), **Canon Hybrid Live Video-Call HUD (`A+C+D`)** (non-blocking Viktor Chondria floating ring card + Oscilloscope → live unobstructed Kurisu video call with `AMADEUS LIVE` HUD bar, voice-reactive SVG waveform through `CallFX` bandpass, and `[1] [2] [3]` terminal quick replies), **Salieri Memory Sync Mini-Talk** (6 canonical branching checks), **Viktor Chondria Command Palette** (`/` or `⌘/Ctrl+K`, including `dmail 15m ...`, `goal ...`, `rain`, `pomo 50`, `quiz`), and **0-byte Akihabara Night Rain streaks** drawn live on Canvas.
- **Power UX, Smart Coding Hooks & Memory Backup:** Accent-insensitive Voice Deck search + `★` pinned favorites, optional `Auto-Login Salieri`, contextual Quick Prompts, 1-click Markdown Daily Lab Report, JSON Salieri Memory Backup/Restore (`amadeus.memory.v1`), file-type context hooks + `90m Burnout Guard`, adaptive polling (`1.6s ↔ 4.0s`), Workflow Nixie Divergence + Reading Steiner, Experiment Goal, and 3-Error Debug Rescue.
- **Lean SEP-1865 Bundle (`3.69 MiB`), Cross-Platform CI & Release Packager:** Clean `src/` architecture bundled deterministically via `scripts/build.py` at **`3.69 MiB`** (`36.9%` of the `10 MiB` SEP-1865 cap — **`6.31 MiB` free headroom**, `8.42 MiB` total runtime install), verified by `scripts/verify.py`, `scripts/test_runtime.py` (`9` unit tests), headless Chrome `@2x` `scripts/visual_test.py` (`18` states), `scripts/package_release.py`, and 4-job Ubuntu/Windows GitHub Actions CI.

---

## Quick Installation

**macOS / Linux:**

```bash
git clone https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity.git
cd amadeus-kurisu-antigravity
chmod +x install.sh && ./install.sh
```

**Windows (PowerShell):**

```powershell
git clone https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity.git
cd amadeus-kurisu-antigravity
.\install.ps1
```

**Activate in Google Antigravity:**
1. Go to **Settings → Appearance → Preset** and select **Amadeus Kurisu**.
2. Click **`+`** in the right **Side Pane** (or open from the left **Sidebar**) → select **Amadeus Kurisu** *(refresh MCP Servers once after installing)*.
3. Type `/amadeus` in chat to work directly alongside Makise Kurisu.

---

## Keyboard Shortcuts

| Key | Action | Key | Action |
| :---: | :--- | :---: | :--- |
| `Space` | Replay / Stop voice (or Pause `05:12` loader) | `T` | Enter / cycle **Thinking Pose** |
| `W` | Toggle **Serious Work Mode** | `Q` | Toggle **Quiet Focus** (high-signal voices only) |
| `P` | Start / Pause **Pomodoro** | `S` | Toggle **Voice Deck (56 voices)** |
| `E` | Toggle **Expressions & Audio Test Panel** | `L` | Toggle **Telemetry, Memory Arc, Subtitles & Purge** |
| `M` / `D` / `X` | Mute **Voice** / **DND** / **Eco Mode** | `?` | Open / close **Keyboard Shortcuts Cheatsheet** |
| `←` / `→` | Seek `±10s` during `05:12` Memory Prologue | `/` / `⌘K` | Open **Viktor Chondria Command Palette** |
| `Esc` | Close modal / drawer, hang up call, or stop audio | | |

---

## Troubleshooting

- **Amadeus pane not visible after running `install.sh` / `install.ps1`:** Refresh MCP Servers in Antigravity (or restart once) so `~/.gemini/config/plugins/steins-gate` reloads cleanly.
- **Panel shows only the Amadeus logo (`System Purged`):** Expected after triggering `Der Alte würfelt nicht`! Click **KHỞI TẠO LẠI HỆ THỐNG** to run (or skip) the `4`-stage Memory Loader back into the Login Screen.
- **Uninstall cleanly:** Run `./uninstall.sh` (`--keep-data` to retain Salieri memory state) on macOS/Linux, or `.\uninstall.ps1` (`-KeepData` optional) on Windows PowerShell.

---

## Noncommercial Licensing & IP Attribution

- **Source Code:** [PolyForm Noncommercial License 1.0.0](LICENSE) (`PolyForm-Noncommercial-1.0.0`) — non-commercial research, personal, hobby, and educational use only.
- **Documentation, Diagrams & Original Media:** [Creative Commons Attribution-NonCommercial 4.0 International (`CC BY-NC 4.0`)](LICENSE-CONTENT).
- **Third-Party IP:** *Steins;Gate*, *Steins;Gate 0*, **Amadeus**, and **Makise Kurisu** motifs belong to **MAGES. Inc., Chiyomaru Studio, and Nitroplus**. See [NOTICE.md](NOTICE.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
