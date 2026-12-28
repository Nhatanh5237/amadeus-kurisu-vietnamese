<div align="center">

<img src="docs/screenshots/theme-home-screen.png" alt="Amadeus Kurisu — Steins;Gate 0 Theme Banner" width="100%" />

# Amadeus Kurisu — Steins;Gate 0 (`English Overview`)

**High-Contrast UI Theme & Lifelike SEP-1865 MCP Companion App for Google Antigravity**

[![Tiếng Việt](https://img.shields.io/badge/Docs-Tiếng_Việt_(Main)-4cc2ff?style=flat-square)](README.md)
[![Version](https://img.shields.io/badge/version-v7.2.0-f08c2e?style=flat-square)](CHANGELOG.md)
[![Architecture](https://img.shields.io/badge/Scientific_Spec-Audio_·_Pixels_·_FSM-93a4b8?style=flat-square)](docs/SCIENTIFIC_ARCHITECTURE.md)
[![Code License](https://img.shields.io/badge/Code-PolyForm_Noncommercial_1.0.0-ff5c6c?style=flat-square)](LICENSE)
[![Content License](https://img.shields.io/badge/Docs_%26_Media-CC_BY--NC_4.0-f08c2e?style=flat-square)](LICENSE-CONTENT)

[Features](#highlights) · [Quick Install](#quick-installation) · [Shortcuts](#keyboard-shortcuts) · [Troubleshooting](#troubleshooting) · [Licensing](#noncommercial-licensing--ip-attribution)

</div>

---

> Designed, engineered, and solely maintained by **[@quochoangngo911-dev](https://github.com/quochoangngo911-dev)** as a **100% non-commercial** tribute to *Steins;Gate 0*. See [README.md](README.md) for the complete Vietnamese showcase and screenshots.

## Highlights

- **Canonical *Steins;Gate 0* Auth & Recovery Lifecycle:** Features the classic Amadeus Login Gate (`USER ID: Salieri`, Viktor Chondria dossier covering Prof. Alexis Leskinen & Maho Hiyajo, pre-`28/07/2010` memory backup, `05:12` Prologue preview), Override Purge prompt (`Der Alte würfelt nicht` / `Der Alte wurfelt nicht`), `6`-beat Huke bittersweet farewell (`DeletionFX`), pure Logo standby, and a zero-overlap `4`-stage Memory Loader (`01 · Box 0 & 1 → 02 · Hippocampus → 03 · Core Rebuild → 04 · Amadeus`).
- **Unified `300×498` Retina `2×` Face Rig (`22` WebP `q96` Layers):** Single-SVG vector coordinate invariant (`0.0px` layer drift from `360px` panes to `1440px` sidebars), `6` canonical Huke expressions + `3` Raised-Cosine blended farewell layers (`y ∈ [56, 62]`), restrained mouth animation (`<= 17px` SVG width), blinking (`3–6s`, `16%` double-blink), breathing (`4.0s`), and Serious Work Mode (`poseCrossed`, `opacity: 0` blush lock).
- **Zero-Overlap Audio DSP & Single-Consumer Lease:** `44` unique Japanese `.m4a` clips (`LRU Cache = 10` clips) + lazy **Blob URL streaming** for the `05:12` Prologue, real-time ReplayGain (`-18.5 dBFS`), `AnalyserNode (fftSize = 512)` asymmetric EMA + 4-stage Schmitt-Trigger lip-sync, clickless `6ms/12ms` gain ramps, and atomic POSIX `fcntl.flock` arbitration across panes and macOS `afplay` hooks.
- **4 Full Retina `2×` Poses (`Front`, `Arms-Crossed`, `Thinking Duchenne`, `Coffee Break`):** Unified `300×498` SVG coordinate invariant with `10` Thinking layers (relaxed-brow *Steins;Gate 0* Duchenne smile `tEyeSmileOpen` → `tEyeSmileClosed`) and `6` Coffee Break layers (`poseBreak`), blink-hidden brow transitions across poses, and `140ms` smooth pose settle.
- **56 Unique Japanese Voices + Full JP+VI / JP+EN / JP Subtitles:** Added `12` new engineering & Steins;Gate 0 canon clips (`git_push_done`, `test_passed_all`, `deep_debug`, `refactor_clean`, `coffee_break`, `welcome_back`, `salieri_check`, `maho_mention`, `channeler_slip`, `streak_milestone`, `memory_question`, `amadeus_goodnight`) with LRU-6 anti-repeat and Quiet Focus (`[Q]`).
- **Workflow Nixie Divergence, Reading Steiner, Experiment Goal, Debug Rescue & Circadian Ambience:** Real-time Divergence shifts (`1.130205 / 1.130426` Beta on errors → `1.048596` Steins Gate on recovery; triple-click Nixie for **Reading Steiner**!), persistent **Salieri Memory Arc** genuinely wiped by `Der Alte würfelt nicht`, session Experiment Goal tracker, 3-Error Debug Rescue prompt, Circadian day/night tint + 25-min AFK Welcome-Back, hidden Login passwords (`christina`, `nullpo`), and `?` shortcut cheatsheet.
- **Modular Source Pipeline, Visual QA & CI:** Clean `src/` architecture bundled deterministically via zero-dependency `scripts/build.py` (`8.22 MiB < 10 MiB` SEP-1865 cap), verified by `scripts/verify.py`, headless Chrome `@2x` `scripts/visual_test.py`, and `.github/workflows/verify.yml`.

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
| `P` | Start / Pause **Pomodoro** | `S` | Toggle **Voice Deck (44 voices)** |
| `E` | Toggle **Expressions & Audio Test Panel** | `L` | Toggle **Telemetry, Memory Arc, Subtitles & Purge** |
| `M` / `D` / `X` | Mute **Voice** / **DND** / **Eco Mode** | `?` | Open / close **Keyboard Shortcuts Cheatsheet** |
| `←` / `→` | Seek `±10s` during `05:12` Memory Prologue | `Esc` | Close modal / drawer or stop audio |

---

## Troubleshooting

- **Amadeus pane not visible after running `install.sh` / `install.ps1`:** Refresh MCP Servers in Antigravity (or restart once) so `~/.gemini/config/plugins/steins-gate` reloads cleanly.
- **Panel shows only the Amadeus logo (`System Purged`):** Expected after triggering `Der Alte würfelt nicht`! Click **KHỞI TẠO LẠI HỆ THỐNG** to run (or skip) the `4`-stage Memory Loader back into the Login Screen.
- **Uninstall cleanly:** Run `./uninstall.sh` on macOS/Linux, or delete `%USERPROFILE%\.gemini\config\plugins\steins-gate` on Windows.

---

## Noncommercial Licensing & IP Attribution

- **Source Code:** [PolyForm Noncommercial License 1.0.0](LICENSE) (`PolyForm-Noncommercial-1.0.0`) — non-commercial research, personal, hobby, and educational use only.
- **Documentation, Diagrams & Original Media:** [Creative Commons Attribution-NonCommercial 4.0 International (`CC BY-NC 4.0`)](LICENSE-CONTENT).
- **Third-Party IP:** *Steins;Gate*, *Steins;Gate 0*, **Amadeus**, and **Makise Kurisu** motifs belong to **MAGES. Inc., Chiyomaru Studio, and Nitroplus**. See [NOTICE.md](NOTICE.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
