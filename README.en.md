<div align="center">

<img src="docs/screenshots/theme-home-screen.png" alt="Amadeus Kurisu — Steins;Gate 0 Theme Banner" width="100%" />

# Amadeus Kurisu — Steins;Gate 0 (`English Overview`)

**High-Contrast UI Theme & Lifelike SEP-1865 MCP Companion App for Google Antigravity**

[![Tiếng Việt](https://img.shields.io/badge/Docs-Tiếng_Việt_(Main)-4cc2ff?style=flat-square)](README.md)
[![Release](https://img.shields.io/badge/release-v7.4.0-f08c2e?style=flat-square)](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity/releases/tag/v7.4.0)
[![Verification CI](https://img.shields.io/github/actions/workflow/status/quochoangngo911-dev/amadeus-kurisu-antigravity/verify.yml?branch=main&label=CI%20(Ubuntu%20%2B%20Windows)&style=flat-square)](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity/actions/workflows/verify.yml)
[![SEP-1865](https://img.shields.io/badge/SEP--1865-3.69_MiB_%2F_10_MiB-4ade94?style=flat-square)](assets/amadeus-app.html)
[![Local Hooks](https://img.shields.io/badge/Local_Hooks-~0_LLM_Tokens-ffd280?style=flat-square)](#llm-token-cost--resource-footprint)
[![Architecture](https://img.shields.io/badge/Scientific_Spec-Audio_·_Pixels_·_FSM-93a4b8?style=flat-square)](docs/SCIENTIFIC_ARCHITECTURE.md)
[![Code License](https://img.shields.io/badge/Code-PolyForm_Noncommercial_1.0.0-ff5c6c?style=flat-square)](LICENSE)
[![Content License](https://img.shields.io/badge/Docs_%26_Media-CC_BY--NC_4.0-f08c2e?style=flat-square)](LICENSE-CONTENT)

[Highlights](#highlights) · [Showcase](#visual-showcase) · [Token Cost & RAM](#llm-token-cost--resource-footprint) · [Quick Install](#quick-installation) · [Shortcuts](#keyboard-shortcuts) · [Troubleshooting](#troubleshooting) · [Security](SECURITY.md) · [Licensing](#noncommercial-licensing--ip-attribution)

</div>

---

> Designed, engineered, and solely maintained by **[@quochoangngo911-dev](https://github.com/quochoangngo911-dev)** as a **100% non-commercial**, **zero-dependency**, **zero-telemetry** tribute to *Steins;Gate 0*. See [README.md](README.md) for the complete Vietnamese edition and [docs/SCIENTIFIC_ARCHITECTURE.md](docs/SCIENTIFIC_ARCHITECTURE.md) for the formal Audio DSP, Retina `2×` pixel geometry, and FSM specification.

## Highlights

- ***Steins;Gate 0* Living Terminal (`v7.4.0`):**
  - **Canon Hybrid Live Video-Call HUD (`A+C+D`):** Non-blocking Viktor Chondria floating ring card (`4` amber corner brackets, Oscilloscope wave, circular phone actions) that transitions smoothly into a live unobstructed Kurisu video call with `AMADEUS LIVE` HUD bar, voice-reactive SVG waveform through `CallFX` (`340–3400 Hz`), icon-only red hangup button, and `[1] / [2] / [3]` terminal quick replies.
  - **Worldline Timeline SVG & Steins Gate Sweep:** 14-point `worldlineHistory` ring buffer synced across Hooks/Server/UI, Bézier attractor chart (`Beta 1.130205/1.130426 ↔ Alpha 0.571024 ↔ Steins Gate 1.048596`), Beta drift Nixie pulse, and golden convergence sweep.
  - **D-Mail Time-Leap Scheduler, Salieri Memory Quiz & Command Palette:** Schedule future reminders (`15s / 15m / 30m / 1h / Next Session`) with Reading Steiner arrival banner, play `6` canonical branching Memory Checks (`/quiz`), run everything from the keyboard via `/` or `⌘/Ctrl+K`, and toggle **0-byte Akihabara Night Rain** live on Canvas.
- **4 Retina `2×` Poses (`50` WebP `q96` Layers) & Bio-Natural Rig:** Unified SVG `300×498` coordinate invariant (`0.0px` drift across `280px–1440px`) spanning `Front` (`24` layers including `0px`-brow-locked `fEyeLookL/R` micro-saccades & `3` Raised-Cosine farewell layers), `Arms-Crossed`, `Thinking Duchenne`, and `Coffee Break` (`+ 0-byte` procedural SVG steam), driven by unified damped spring physics, emotion-coupled breathing, `70ms` eye-before-voice reaction beat, `28s` emotional decay, Mood Momentum, and Hold-to-Headpat.
- **56 Unique Japanese Voices + Lazy `05:12` MCP Prologue:** `56` unique `48 kbps` `32 kHz` mono AAC-LC clips (`LRU = 10` + idle pre-warm `< 5ms`), formant-weighted (`280 Hz – 3.4 kHz`) 4-stage lip-sync, `CallFX` smartphone filter, `Night 70%` soft volume, 0-byte procedural Lab/Rain ambience, and on-demand stereo Prologue via MCP `get_prologue` (`0 B` in HTML).
- **Canonical Auth, Memory Purge & Smart Coding Hooks:** Classic `Salieri` Login Gate (plus `AutoLogin` & `christina`/`nullpo` easter eggs), `Der Alte würfelt nicht` override (`6`-beat farewell → logo standby → `4`-stage Memory Loader), file-type context hooks, `90m Burnout Guard`, `3-Error Debug Rescue`, Voice Deck search + `★` pins, Daily Lab Report Markdown, JSON Memory Backup/Restore (`amadeus.memory.v1`), and POSIX `fcntl.flock` Single-Consumer Lease (zero audio overlap).
- **Lean SEP-1865 Architecture & Cross-Platform CI:** Deterministic `src/` → `assets/amadeus-app.html` bundler at **`3.69 MiB`** (`36.9%` of the `10 MiB` SEP-1865 cap — **`6.31 MiB` free headroom**, `8.42 MiB` runtime install), verified by `scripts/verify.py`, `9` stdlib unit tests (`scripts/test_runtime.py`), `18`-state headless Chrome `@2x` visual QA (`scripts/visual_test.py`), `scripts/package_release.py`, and **4-job Ubuntu/Windows GitHub Actions CI**.

---

## Visual Showcase

<div align="center">

**Canon Hybrid Live Video-Call HUD (`A + C + D`): Floating Viktor Chondria Ring Card → Live Video Call**

<img src="docs/screenshots/mcp-call-hud-pair.png" alt="Hybrid A+C+D Amadeus Call HUD — Incoming Ring Card and Live Video Call" width="100%" />

<br/><br/>

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Worldline Timeline SVG, D-Mail &amp; Memory Backup</strong><br/><br/>
      <img src="docs/screenshots/mcp-worldline-menu.png" alt="Worldline Timeline SVG and D-Mail Menu Drawer" width="100%" />
    </td>
    <td align="center" width="50%">
      <strong>Viktor Chondria Command Palette (<code>/</code> or <code>⌘K</code>)</strong><br/><br/>
      <img src="docs/screenshots/mcp-command-palette.png" alt="Viktor Chondria Command Palette" width="100%" />
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>D-Mail Arrival &amp; Akihabara Night Rain Canvas</strong><br/><br/>
      <img src="docs/screenshots/mcp-dmail-rain.png" alt="D-Mail Arrival with Akihabara Night Rain" width="100%" />
    </td>
    <td align="center" width="50%">
      <strong>Canonical <em>Steins;Gate 0</em> Login Gate &amp; Memory Dossier</strong><br/><br/>
      <img src="docs/screenshots/mcp-login-screen.png" alt="Steins;Gate 0 Amadeus Login Gate" width="100%" />
    </td>
  </tr>
</table>

</div>

---

## LLM Token Cost & Resource Footprint

| Usage Mode | Extra LLM Tokens | Technical Details |
| :--- | :---: | :--- |
| **Side Pane & Direct UI** *(petting, Voice Deck, Pomodoro, D-Mail, Command Palette `/`, Live Calls)* | **`0` tokens** | Runs 100% locally via `amadeus_sync` (`visibility: ["app"]`). The `3.69 MiB` HTML bundle is **never** sent to the LLM. |
| **Automatic Coding / Git / Build / Burnout / Auto-Call Hooks** | **`0` tokens** | `hooks/amadeus-hook.py` runs locally in pure Python `3.9+` and returns `{}` to the host. |
| **Idle Plugin Standby** *(installed, `/amadeus` not invoked)* | **`~60–80` tokens** *(fixed)* | Antigravity loads `open_amadeus` and `amadeus_react` lazily (names + short skill summary only). |
| **Explicit `/amadeus` Persona Mode** *(first turn / per reaction)* | **`~2,800` once · `~150–250` / call** | Loads `SKILL.md` + `amadeus_react` schema once, then tiny JSON mood/voice triggers when AI replies in-character. |

- **Measured RAM:** `~15 MB` idle MCP server (`~46 MB` active), `0 MB` background hooks (`~0.2s` burst), `+~92 MB` WebView when open (`JS Heap 6.0–8.0 MB`, `LRU = 10` decoded voices, Adaptive Polling `1.6s ↔ 4.0s`).

---

## Quick Installation

> **Option 1 — Pre-packaged Release (recommended):** Download `amadeus-kurisu-v7.4.0.tar.gz` *(macOS/Linux)* or `amadeus-kurisu-v7.4.0.zip` *(Windows)* + `SHA256SUMS.txt` from **[GitHub Releases `v7.4.0`](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity/releases/tag/v7.4.0)**, extract, and run `./install.sh` or `.\install.ps1`.

**Option 2 — From Git (`macOS / Linux`):**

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
3. Press **`/`** or **`⌘K`** for the Command Palette, or type **`/amadeus`** in chat to talk directly with Makise Kurisu.

---

## Keyboard Shortcuts

| Key | Action | Key | Action |
| :---: | :--- | :---: | :--- |
| `/` / `⌘K` | Open **Viktor Chondria Command Palette** | `Space` | Replay / Stop voice *(or Pause `05:12` loader)* |
| `T` | Enter / cycle **Thinking Pose** | `S` | Toggle **Voice Deck (`56` voices + search)** |
| `W` | Toggle **Serious Work Mode** | `Q` | Toggle **Quiet Focus** *(high-signal only)* |
| `P` | Start / Pause **Pomodoro** | `L` | Toggle **Menu, Worldline Timeline, D-Mail & Purge** |
| `E` | Toggle **Expressions & DSP Test Panel** | `M` / `D` / `X` | Mute **Voice** / **DND** / **Eco Mode** |
| `1` / `2` / `3` | **Quick Call Replies** during Live Call | `?` | Open / close **Keyboard Shortcuts Cheatsheet** |
| `←` / `→` | Seek `±10s` during `05:12` Memory Prologue | `Enter` / `Esc` | Login / Accept / Hang up / Close drawer or modal |

---

## Troubleshooting

- **Amadeus pane not visible after installing:** Refresh MCP Servers in Antigravity (or restart once) so `~/.gemini/config/plugins/steins-gate` reloads cleanly.
- **Panel shows only the Amadeus logo (`System Purged`):** Expected after triggering `Der Alte würfelt nicht`! Click **KHỞI TẠO LẠI HỆ THỐNG** to run (or skip) the `4`-stage Memory Loader back into the Login Screen.
- **Uninstall cleanly:** Run `./uninstall.sh` (`--keep-data` to retain Salieri memory state) on macOS/Linux, or `.\uninstall.ps1` (`-KeepData` optional) on Windows PowerShell.

---

## Noncommercial Licensing & IP Attribution

- **Source Code:** [PolyForm Noncommercial License 1.0.0](LICENSE) (`PolyForm-Noncommercial-1.0.0`) — non-commercial research, personal, hobby, and educational use only.
- **Documentation, Diagrams & Original Media:** [Creative Commons Attribution-NonCommercial 4.0 International (`CC BY-NC 4.0`)](LICENSE-CONTENT).
- **Third-Party IP:** *Steins;Gate*, *Steins;Gate 0*, **Amadeus**, and **Makise Kurisu** motifs belong to **MAGES. Inc., Chiyomaru Studio, and Nitroplus** (original artwork by **Huke**, Japanese voice by **Asami Imai**). See [NOTICE.md](NOTICE.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
