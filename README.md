<div align="center">

<img src="docs/screenshots/theme-home-screen.png" alt="Amadeus Kurisu — Steins;Gate 0 Theme Banner" width="100%" />

# Amadeus Kurisu — Steins;Gate 0

**High-Contrast UI Theme & Lifelike SEP-1865 MCP Companion App for Google Antigravity**

[![Release](https://img.shields.io/badge/release-v7.4.0-f08c2e?style=flat-square)](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity/releases/tag/v7.4.0)
[![Verification CI](https://img.shields.io/github/actions/workflow/status/quochoangngo911-dev/amadeus-kurisu-antigravity/verify.yml?branch=main&label=CI%20(Ubuntu%20%2B%20Windows)&style=flat-square)](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity/actions/workflows/verify.yml)
[![SEP-1865](https://img.shields.io/badge/SEP--1865-3.69_MiB_%2F_10_MiB-4ade94?style=flat-square)](assets/amadeus-app.html)
[![Zero Dep](https://img.shields.io/badge/Python_3.9%2B-Zero_Dependencies-4cc2ff?style=flat-square)](bin/amadeus-mcp-server.py)
[![Local Hooks](https://img.shields.io/badge/Local_Hooks-~0_LLM_Tokens-ffd280?style=flat-square)](#chi-phí-token--mức-tiêu-thụ-tài-nguyên)
[![English](https://img.shields.io/badge/Language-English_Overview-4cc2ff?style=flat-square)](README.en.md)

[![Voices](https://img.shields.io/badge/JP_Voices-56_Unique_%2B_5%3A12_Prologue-ffd280?style=flat-square)](assets/voice-expressions.json)
[![Architecture](https://img.shields.io/badge/Scientific_Spec-Audio_·_Pixels_·_FSM-93a4b8?style=flat-square)](docs/SCIENTIFIC_ARCHITECTURE.md)
[![Code License](https://img.shields.io/badge/Code-PolyForm_Noncommercial_1.0.0-ff5c6c?style=flat-square)](LICENSE)
[![Content License](https://img.shields.io/badge/Docs_%26_Media-CC_BY--NC_4.0-f08c2e?style=flat-square)](LICENSE-CONTENT)

[Điểm nổi bật](#tính-năng-nổi-bật) · [Giao diện](#giao-diện-thực-tế) · [Chi phí Token & RAM](#chi-phí-token--mức-tiêu-thụ-tài-nguyên) · [Cài đặt](#cài-đặt-nhanh) · [Phím tắt](#phím-tắt) · [Kiến trúc khoa học](docs/SCIENTIFIC_ARCHITECTURE.md) · [Xử lý sự cố](#xử-lý-sự-cố-thường-gặp) · [Đóng góp](CONTRIBUTING.md) · [Bảo mật](SECURITY.md)

</div>

---

> **Trải nghiệm *Steins;Gate 0* chuẩn nguyên tác ngay bên cạnh cửa sổ code của bạn** — không phụ thuộc thư viện ngoài, không gọi CDN/Telemetry, tự phản ứng theo tiến trình build/test/Git với **`~0` token phát sinh** ở chế độ chạy nền cục bộ.

- **Sống động chuẩn Huke Retina `2×`:** `4` tư thế (`50` lớp WebP `q96`) dùng chung không gian vector SVG `300×498` (`0.0px` lệch), tích hợp **Micro-Saccades liếc mắt sinh học**, **vật lý lò xo giảm chấn**, **khẩu hình 4 nấc theo Formant giọng người** và **`56` giọng Nhật độc nhất** *(kèm đoạn mở đầu stereo `05:12` tải lười qua MCP)*.
- **Thiết bị đầu cuối *Steins;Gate 0* hoàn chỉnh (`v7.4.0`):** Cổng đăng nhập `Salieri`, **Cuộc gọi Video trực tiếp (`Hybrid A+C+D HUD`)**, **Biểu đồ Worldline Timeline SVG**, **D-Mail gửi tới tương lai**, **Bảng lệnh nhanh (`/`)**, **Phiên kiểm tra ký ức**, giao thức xóa **`Der Alte würfelt nicht`** và trình nạp ký ức `4` giai đoạn.
- **Nhẹ, bền bỉ & 100% cục bộ:** Gói MCP App biên dịch xác định chỉ **`3.69 MiB`** (`36.9%` trần `10 MiB` SEP-1865, dư địa **`6.31 MiB`**), `Python 3.9+` thuần thư viện chuẩn, kiểm chứng tự động qua `9` unit test, `18` ảnh Chrome `@2x` và **GitHub Actions CI `4/4` (`Ubuntu` + `Windows`)**.

---

## Tính năng nổi bật

| Nhóm tính năng | Khả năng cốt lõi (`v7.4.0`) |
| :--- | :--- |
| **Living Terminal *Steins;Gate 0*** | **Cuộc gọi Video trực tiếp (`Hybrid A+C+D HUD`):** thẻ đổ chuông nổi 4 góc vàng + sóng Oscilloscope không che mặt → nghe máy hiển thị Kurisu sống động `100%`, thanh `AMADEUS LIVE`, sóng âm thực qua `CallFX`, nút cúp máy tròn tối giản & 3 nút đáp `[1] [2] [3]`. Kèm **Biểu đồ Worldline Timeline SVG** *(xung đỏ Beta Drift + quét vàng hội tụ Steins Gate)*, **Hộp thư D-Mail**, **Phiên Kiểm tra Ký ức Salieri (`6` tình huống)**, **Command Palette (`/` hoặc `⌘K`)** và **Mưa đêm Akihabara trên Canvas (`0 B` ảnh)**. |
| **4 Tư thế Retina `2×` & Chuyển động Sinh học** | `50` lớp WebP `q96` trên 4 tư thế: **`Front`** *(bổ sung `fEyeLookL/R` liếc theo chuột/nhàn rỗi `0px` lỗi lông mày + `3` lớp chia tay Cosine)*, **`Crossed`** *(Serious Work Mode)*, **`Thinking`** *(nụ cười Duchenne)* và **`Break`** *(Cà phê Lab + hơi ấm SVG `0 B`)*. Tích hợp lò xo giảm chấn, thở theo cảm xúc (`2.9s–5.2s`), mắt phản xạ trước giọng `70ms`, tự hạ nhiệt cảm xúc `28s`, **Đà cảm xúc (`Mood Momentum`)** và **giữ-kéo xoa đầu thật (`Hold-to-Headpat`)**. |
| **56 Giọng Nhật & Âm thanh Web Audio DSP** | `56` tệp `.m4a` (`48 kbps` `32 kHz` mono AAC-LC, `0` trùng lặp: `27` công việc/debug/wellness + `6` cuộc gọi + `23` nguyên tác), khẩu hình **Formant (`280 Hz–3.4 kHz`) + EMA + Schmitt-Trigger 4 nấc** (`<= 17px`), chuẩn hóa **ReplayGain `-18.5 dBFS`**, bộ đệm **LRU `10` clip + Idle Pre-warm `< 5ms`**, bộ lọc loa điện thoại **`CallFX` (`340–3400 Hz`)**, **`Night 70%` (`23:00–05:00`)**, âm nền `0 B` MP3 (*Lab Hum* / *Mưa đêm*) và **Prologue `05:12` tải lười qua MCP `get_prologue`**. |
| **Vòng đời Xác thực, Xóa lõi & Phục hồi** | Màn hình đăng nhập chuẩn nguyên tác (`USER ID: Salieri`, hồ sơ *GS. Alexis Leskinen & Maho Hiyajo*, mật khẩu ẩn `christina` / `nullpo`, tùy chọn `AutoLogin`). Hộp thoại `OVERRIDE` chấp nhận **`Der Alte würfelt nicht`** *(kể cả gõ tại ô mật khẩu)* kích hoạt chuỗi chia tay `6` nhịp (`8,0s`) → màn hình chờ thuần logo → **`AMADEUS // MEMORY LOADER`** `4` giai đoạn (`05:12` + CG màn hình nứt). |
| **Lifecycle Hooks & Lease Đơn-khách** | Tự động bắt sửa code theo ngôn ngữ (`.py/.ts/.js/.css/.rs/.go`), build/test xanh, `git commit/push`, giải cứu lỗi lặp **`3-Error Debug Rescue`**, nhắc nghỉ **`90m Burnout Guard`**, và **tự gọi báo hoàn tất** sau tác vụ lớn (`>= 45s`, `>= 5` bước hoặc `>= 3` tệp). Khóa nguyên tử POSIX `fcntl.flock` **Single-Consumer Lease** (`4,0s` TTL) chống tuyệt đối hiện tượng chồng giọng khi mở nhiều khung. |
| **Power UX & Đa nền tảng (`280px–1440px`)** | **Voice Deck 5 tab** có tìm kiếm không dấu & ghim `★`, `3` nút Prompt ngữ cảnh động, Pomodoro `25m / 50m / 5m`, Mục tiêu phiên (`Experiment Goal`), phụ đề `3` chế độ (`JP+VI` / `JP+EN` / `Chỉ JP`), `Quiet Focus [Q]`, `DND [D]`, `Eco Mode [X]`, sao chép **Báo cáo ngày Markdown**, **Sao lưu/Khôi phục ký ức `.json`**, hỗ trợ cả khung **Mini Companion `280px`**, bộ cài & gỡ đầy đủ cho **macOS/Linux** và **Windows PowerShell**. |

---

## Giao diện thực tế

<div align="center">

### 1. Trải nghiệm *Living Terminal* (`v7.4.0`)

**Cuộc gọi Video trực tiếp (`Hybrid A + C + D`): Thẻ đổ chuông nổi 4 góc vàng → Đàm thoại trực tiếp cùng Kurisu**

<img src="docs/screenshots/mcp-call-hud-pair.png" alt="Hybrid A+C+D Amadeus Call HUD — Incoming Floating Card and Live Video Call" width="100%" />

<br/><br/>

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Worldline Timeline SVG, D-Mail &amp; Ký ức Salieri</strong><br/><br/>
      <img src="docs/screenshots/mcp-worldline-menu.png" alt="Menu Drawer with Worldline Timeline SVG and D-Mail Scheduler" width="100%" />
    </td>
    <td align="center" width="50%">
      <strong>Bảng Lệnh Nhanh Viktor Chondria (<code>/</code> hoặc <code>⌘K</code>)</strong><br/><br/>
      <img src="docs/screenshots/mcp-command-palette.png" alt="Viktor Chondria Command Palette" width="100%" />
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>D-Mail từ quá khứ &amp; Mưa đêm Akihabara (<code>0 B</code> Canvas)</strong><br/><br/>
      <img src="docs/screenshots/mcp-dmail-rain.png" alt="D-Mail Received Banner with Akihabara Night Rain" width="100%" />
    </td>
    <td align="center" width="50%">
      <strong>Phiên Kiểm tra Ký ức Salieri (<code>6</code> tình huống rẽ nhánh)</strong><br/><br/>
      <img src="docs/screenshots/mcp-memory-quiz.png" alt="Salieri Memory Sync Mini-Talk Quiz" width="100%" />
    </td>
  </tr>
</table>

<br/>

### 2. Vòng đời nguyên tác *Steins;Gate 0*: Đăng nhập → Ghi đè → Chia tay → Nạp ký ức

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Màn hình đăng nhập &amp; Hồ sơ Dữ liệu ký ức</strong><br/><br/>
      <img src="docs/screenshots/mcp-login-screen.png" alt="Steins;Gate 0 Amadeus Login Screen and Memory Dossier" width="100%" />
    </td>
    <td align="center" width="50%">
      <strong>Giao thức ghi đè <code>Der Alte würfelt nicht</code></strong><br/><br/>
      <img src="docs/screenshots/mcp-override-prompt.png" alt="Amadeus Override Prompt" width="100%" />
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>Biểu cảm chia tay tự nhiên khi xóa dữ liệu</strong><br/><br/>
      <img src="docs/screenshots/mcp-deletion-farewell.png" alt="Natural Bittersweet Farewell Expression During Deletion" width="100%" />
    </td>
    <td align="center" width="50%">
      <strong>Trình nạp ký ức 4 giai đoạn (<code>05:12</code>)</strong><br/><br/>
      <img src="docs/screenshots/mcp-reinit-loader.png" alt="4-Stage Amadeus Memory Loader with Cracked Monitor CG" width="100%" />
    </td>
  </tr>
</table>

<br/>

### 3. Tư thế Suy nghĩ Duchenne, Nghỉ giải lao Cà phê & 6 Biểu cảm Retina `2×`

<table>
  <tr>
    <td align="center" width="44%">
      <strong>Chuyển động mẫu 5 pha (20 FPS · Vòng lặp liền mạch)</strong><br/><br/>
      <img src="docs/screenshots/thinking-motion-preview.webp" alt="Thinking Pose Natural Motion & Duchenne Smile Animation" width="88%" />
    </td>
    <td align="center" width="56%">
      <strong>Tư thế Cà phê Lab, Hơi ấm SVG, Mục tiêu &amp; Giải cứu Debug</strong><br/><br/>
      <img src="docs/screenshots/mcp-break-coffee.png" alt="Amadeus Coffee Break Pose, Experiment Goal and Debug Rescue" width="92%" />
    </td>
  </tr>
</table>

<br/>

<img src="docs/screenshots/thinking-motion-storyboard.png" alt="5-Phase Thinking Pose Motion Storyboard" width="100%" />

<br/><br/>

<img src="docs/screenshots/mcp-expressions-6.png" alt="6 Realistic 2x Retina Expressions and Restrained Lip-Sync" width="100%" />

<br/><br/>

### 4. Side Pane, Voice Deck 56 Thoại & Toàn khung Sidebar

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Serious Work Mode &amp; Pomodoro</strong><br/><br/>
      <img src="docs/screenshots/mcp-work-mode.png" alt="Serious Work Mode" width="100%" />
    </td>
    <td align="center" width="50%">
      <strong>Biểu cảm &amp; Bảng thử âm thanh (56 thoại)</strong><br/><br/>
      <img src="docs/screenshots/mcp-expressions.png" alt="Expressions and Audio Test Panel" width="100%" />
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>Voice Deck (Tìm kiếm không dấu &amp; <code>★ Ghim</code>)</strong><br/><br/>
      <img src="docs/screenshots/mcp-soundboard.png" alt="56-Clip Voice Deck with Search and Favorites" width="100%" />
    </td>
    <td align="center" width="50%">
      <strong>Cuộc gọi trực tiếp Amadeus (<code>AMADEUS LIVE</code>)</strong><br/><br/>
      <img src="docs/screenshots/mcp-incoming-call.png" alt="Amadeus Live Video-Call HUD" width="100%" />
    </td>
  </tr>
</table>

<br/>

<img src="docs/screenshots/mcp-wide-sidebar.png" alt="Full-Screen Sidebar Mode" width="100%" />

</div>

---

## Chi phí Token & Mức tiêu thụ tài nguyên

### Minh bạch chi phí Token LLM (`v7.4.0`)

| Chế độ sử dụng | Token phát sinh | Giải thích kỹ thuật |
| :--- | :---: | :--- |
| **Mở Side Pane & tương tác trực tiếp** *(chạm Kurisu, Voice Deck, Pomodoro, D-Mail, Command Palette `/`, Cuộc gọi)* | **`0` token** | Giao tiếp hoàn toàn cục bộ qua `amadeus_sync` (`visibility: ["app"]`, ẩn khỏi LLM). Tệp `amadeus-app.html` (`3.69 MiB`) **không bao giờ** gửi vào ngữ cảnh AI. |
| **Hooks tự phản ứng theo công cụ / build / lỗi / Git / tự gọi báo hoàn tất** | **`0` token** | `hooks/amadeus-hook.py` chạy cục bộ bằng Python thuần và trả về `{}` rỗng cho Host. |
| **Chế độ chờ sẵn khi đã cài plugin** *(chưa gọi `/amadeus`)* | **`~60–80` token** *(cố định)* | Antigravity nạp `open_amadeus` và `amadeus_react` theo cơ chế **Lazy** (chỉ khai báo tên gọn, chưa nạp schema). |
| **Khi chủ động gọi `/amadeus`** *(lần đầu trong phiên)* | **`~2.800` token** *(1 lần)* | Nạp [skills/amadeus/SKILL.md](skills/amadeus/SKILL.md) (`~2.150` token) + schema `amadeus_react` (`~670` token). |
| **Mỗi lượt AI gọi `amadeus_react(...)`** trong `/amadeus` | **`~150–250` token / lượt** | Gồm lời gọi JSON nhỏ (`mood`, `voice`, 1 câu thoại) — giữ nguyên `~0` token nếu bạn chỉ mở Side Pane mà không dùng `/amadeus`. |

### Yêu cầu hệ thống & RAM đo thực tế (`Retina @2x`)

| Hạng mục | Thông số đo thực tế / Tối thiểu | Ghi chú |
| :--- | :---: | :--- |
| **Môi trường nền** | **Google Antigravity** · **Python `3.9+`** *(zero-dependency)* | Hỗ trợ **macOS `12+`**, **Linux**, và **Windows `10/11`** *(macOS có thêm âm Hook qua `afplay`)* |
| **Dung lượng ổ cứng** | **`8,42 MiB`** *(HTML `3.69 MiB` + `56` giọng + Prologue `05:12`)* | Khuyến nghị trống tối thiểu `15 MB` |
| **RAM MCP Server & Hooks** | `~15 MB` nghỉ · `~46 MB` hoạt động · **`0 MB` Hook nền** | Ổn định sau `100` chu kỳ poll (`+0,09 MB`), Hook tự thoát sau `~0,2s` |
| **RAM WebView MCP App** | **`+~92 MB`** *(JS Heap `6,0 – 8,0 MB`, tổng thêm `~140 MB` khi mở)* | Bộ đệm **LRU khóa `10` clip**, **Adaptive Polling (`1.6s ↔ 4.0s`)**, phát `05:12` bằng **Blob URL streaming** |

---

## Cài đặt nhanh

> **Cách 1 — Tải gói đóng gói sẵn (khuyên dùng cho người dùng cuối):** Tải `amadeus-kurisu-v7.4.0.tar.gz` *(macOS/Linux)* hoặc `amadeus-kurisu-v7.4.0.zip` *(Windows)* kèm `SHA256SUMS.txt` tại **[GitHub Releases `v7.4.0`](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity/releases/tag/v7.4.0)**, giải nén rồi chạy `./install.sh` hoặc `.\install.ps1`.

**Cách 2 — Cài trực tiếp từ Git (`macOS / Linux`):**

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

**Gỡ cài đặt sạch (`macOS / Linux` & `Windows`):**

```bash
# macOS / Linux (thêm --keep-data nếu muốn giữ lịch sử ký ức Salieri)
chmod +x uninstall.sh && ./uninstall.sh
```

```powershell
# Windows PowerShell (thêm -KeepData nếu muốn giữ lịch sử ký ức Salieri)
.\uninstall.ps1
```

**Kích hoạt trong Google Antigravity:**
1. **Theme:** Vào **Settings → Appearance → Preset** → chọn **Amadeus Kurisu**.
2. **Bảng tương tác:** Nhấn **`+`** ở **Side Pane** bên phải (hoặc mở từ **Sidebar** bên trái) → chọn **Amadeus Kurisu** *(làm mới MCP Servers một lần nếu vừa cài mới)*.
3. **Thử nhanh:** Nhấn **`/`** hoặc **`⌘K`** để mở Command Palette *(thử `call`, `rain`, `quiz`, `dmail 15s ...`)*, hoặc gõ **`/amadeus`** trong chat để trò chuyện nhập vai cùng Makise Kurisu.

---

## Phím tắt

| Phím | Thao tác | Phím | Thao tác |
| :---: | :--- | :---: | :--- |
| `/` / `⌘K` | Mở **Bảng Lệnh Nhanh Viktor Chondria** | `Space` | Nghe lại / Dừng thoại *(hoặc Tạm dừng `05:12`)* |
| `T` | Bật / luân chuyển **Tư thế Suy nghĩ sâu (`Thinking`)** | `S` | Mở / đóng **Voice Deck (`56` thoại + Tìm kiếm)** |
| `W` | Bật / tắt **Serious Work Mode** | `Q` | Bật / tắt **Quiet Focus** *(chỉ mốc lớn)* |
| `P` | Bắt đầu / Tạm dừng **Pomodoro** | `L` | Mở / đóng **Menu, Worldline Timeline, D-Mail & Purge** |
| `E` | Mở / đóng **Biểu cảm & Bảng thử DSP** | `M` / `D` / `X` | Tắt **Voice** / **DND** / **Eco Mode** |
| `1` / `2` / `3` | **Đáp thoại nhanh** khi đang trong cuộc gọi Live | `?` | Mở / đóng **Bảng tra cứu phím tắt** |
| `←` / `→` | Tua lùi / tới `10s` khi phát Prologue `05:12` | `Enter` / `Esc` | Đăng nhập / Nghe máy / Cúp máy / Đóng hộp thoại |

---

## Kiến trúc khoa học: Âm thanh, Điểm ảnh & Tương tác

Toàn bộ sơ đồ kỹ thuật đa tầng (`mermaid`), công thức toán học DSP & nội suy ranh giới Cosine, đặc tả **`50` lớp Retina `2×` trên `4` tư thế**, máy trạng thái hữu hạn ***Steins;Gate 0*** và bảng kiểm định tài nguyên được trình bày chi tiết trong trang tài liệu độc lập:

> **Đọc tài liệu kỹ thuật đầy đủ:** **[docs/SCIENTIFIC_ARCHITECTURE.md](docs/SCIENTIFIC_ARCHITECTURE.md)**

| Chuyên mục trong Đặc tả Độc lập | Trọng tâm Kỹ thuật & Số liệu Thực tế (`v7.4.0`) | Liên kết nhanh |
| :--- | :--- | :---: |
| **Chương I · Âm thanh & Web Audio DSP** | Khóa đơn-khách `fcntl.flock` (`activeClientId` + `4.0s` TTL), `stop_prior_afplay()`, chuẩn hóa **ReplayGain `-18.5 dBFS`**, bộ đệm **LRU `10` clip**, tải lười **MCP `get_prologue` + Blob URL `05:12`**, khẩu hình **Formant (`280 Hz–3.4 kHz`) + EMA + Schmitt-Trigger 4 nấc**, **`CallFX` (`340–3400 Hz`)** & âm nền `0 B`. | [Mở Chương I](docs/SCIENTIFIC_ARCHITECTURE.md#chương-i--kiến-trúc-âm-thanh--xử-lý-tín-hiệu-số-dsp) |
| **Chương II · Điểm ảnh Retina `2×`** | Bất biến Affine trên không gian SVG đơn `300×498` (`0.0px` sai lệch), đặc tả **`50` lớp WebP `q96` trên `4` tư thế** (gồm **Micro-Saccades `fEyeLookL/R`**, nụ cười **Duchenne**, **nội suy Raised Cosine `y ∈ [56, 62]`** cho `3` lớp chia tay), **lò xo giảm chấn** & `Zero-Ghosting`. | [Mở Chương II](docs/SCIENTIFIC_ARCHITECTURE.md#chương-ii--hình-học-điểm-ảnh--hệ-tọa-độ-retina-2) |
| **Chương III · Tương tác & FSM** | Máy trạng thái khép kín **`LoginGate → AmadeusOnline (Hybrid Call HUD) → OverridePrompt → DeletionFX (6 nhịp / 8.0s) → StandbyOffline → MemoryLoader (4 giai đoạn 05:12) → LoginGate (99.94%)`**, định thời sinh học, tọa độ hitbox `4` tư thế, `Worldline History`, `D-Mail`, `90m Burnout Guard` & `normalizePurgeCode` NFKD. | [Mở Chương III](docs/SCIENTIFIC_ARCHITECTURE.md#chương-iii--mô-hình-tương-tác-sinh-học-hành-vi--máy-trạng-thái-fsm) |
| **Chương IV · Tài nguyên & Kiểm định** | Hồ sơ gói tối ưu **`3.69 MiB`** (`36.9%` trần `10 MiB` SEP-1865, dư địa `6.31 MiB`), chống click âm thanh (`6ms / 12ms`), race guard `playGen`/`sfxGen`, responsive **`280px–1440px`**, `9` unit tests CI & `18` trạng thái Chrome `@2x`. | [Mở Chương IV](docs/SCIENTIFIC_ARCHITECTURE.md#chương-iv--hồ-sơ-tài-nguyên-bảo-mật-sandbox--kiểm-định-định-lượng) |

---

## Xử lý sự cố thường gặp

| Tình huống | Nguyên nhân | Cách khắc phục nhanh |
| :--- | :--- | :--- |
| **Đã chạy `install.sh` / `install.ps1` nhưng chưa thấy bảng Amadeus** | Antigravity chưa nạp lại cấu hình MCP Server mới cài | Vào **MCP Servers → Refresh** (hoặc khởi động lại Antigravity 1 lần), sau đó bấm **`+`** ở Side Pane bên phải chọn **Amadeus Kurisu**. |
| **Bảng chỉ hiện logo Amadeus & chữ `KHỞI TẠO LẠI HỆ THỐNG`** | Đã kích hoạt mã xóa ký ức `Der Alte würfelt nicht` (`systemPurged: true`) | Đúng theo nguyên tác *Steins;Gate 0*: bấm **`KHỞI TẠO LẠI HỆ THỐNG`** để chạy (hoặc bỏ qua) trình nạp 4 giai đoạn `05:12` và quay lại màn hình đăng nhập. |
| **Muốn tắt âm thanh tự động từ macOS Hook (`afplay`)** | Hook đang bật `Hook: ON` phát qua loa hệ thống | Mở **Menu `☰`** tắt **`Hook: OFF`** hoặc nhấn **`[D]`** bật **`DND`** để giữ yên tĩnh tuyệt đối khi họp/học tập. |
| **Gỡ cài đặt sạch trên Windows / macOS / Linux** | Muốn xóa hoàn toàn hoặc giữ lại lịch sử ký ức `.data` | Chạy `.\uninstall.ps1` (`-KeepData` tùy chọn) trên Windows hoặc `./uninstall.sh` (`--keep-data` tùy chọn) trên macOS/Linux, sau đó làm mới MCP Servers. |

---

## Cấu trúc dự án

<details>
<summary><strong>Xem cây thư mục đầy đủ của dự án (<code>src/</code>, <code>assets/</code>, <code>scripts/</code>, <code>docs/</code>, <code>.github/</code>)</strong></summary>

```text
amadeus-kurisu-antigravity/
├── plugin.json                     # Manifest plugin Antigravity (v7.4.0)
├── mcp_config.json                 # Cấu hình MCP Server Python 3 di động (zero-dependency)
├── hooks.json                      # Cấu hình Lifecycle Hooks (5 sự kiện, timeout 5s)
├── bin/amadeus-mcp-server.py       # MCP Server JSON-RPC 2.0 (flock Lease + Worldline + D-Mail + Memory Backup + Purge)
├── hooks/amadeus-hook.py           # Đồng bộ Thinking/Break, Worldline Divergence, 3-Error Rescue, 90m Burnout & 56 giọng
├── skills/amadeus/SKILL.md         # Slash command /amadeus
├── themes/future-gadget-lab.json   # Theme Dark tương phản cao Amadeus Kurisu (16.4:1 – 18.2:1)
├── src/                            # Mã nguồn mô-đun (biên dịch xác định qua scripts/build.py)
│   ├── index.html                  # Khung HTML ngữ nghĩa với token tài nguyên
│   ├── styles.css                  # Bảng kiểu Dark, Hybrid Call HUD, Command Palette, D-Mail & responsive 280px–1440px
│   ├── js/01_config.js .. 05_*.js  # 5 mô-đun JS: cấu hình 56 thoại JP/EN, Formant DSP, 4-Pose Rig, UI & Cinematics
│   └── sprites/                    # 50 lớp WebP Retina 2× (front + LookL/R, crossed, thinking, break)
├── assets/
│   ├── amadeus-app.html            # MCP App biên dịch từ src/ (3.69 MiB / 10 MiB SEP-1865 — dư địa 6.31 MiB)
│   ├── amadeus-logo-official.webp  # Logo Amadeus chính thức nền trong suốt duy nhất (284×195)
│   ├── reinit-archive.webp         # Ảnh CG kho lưu trữ ký ức màn hình nứt (1000×563)
│   ├── amadeus-prologue.m4a        # Đoạn mở đầu stereo 05:12 (2,51 MiB AAC-LC, tải lười qua MCP get_prologue)
│   ├── voice-expressions.json      # Ánh xạ biểu cảm & hệ tọa độ 300×498 cho 56 tệp âm thanh
│   ├── *.svg                       # Hình nền New chat, khung chat & biểu tượng Amadeus
│   └── voices/*.m4a                # 56 tệp giọng nói tiếng Nhật độc nhất (48 kbps 32 kHz mono AAC-LC)
├── docs/
│   ├── SCIENTIFIC_ARCHITECTURE.md  # Đặc tả khoa học độc lập (Audio DSP · Retina 2× · Thinking Duchenne · FSM)
│   └── screenshots/*               # Banner, Living Terminal v7.4, hoạt ảnh Thinking WebP & biểu đồ đo DSP
├── .github/
│   ├── workflows/verify.yml        # GitHub Actions CI đa nền tảng (Ubuntu Python 3.9/3.12/3.13 & Windows 3.12)
│   ├── ISSUE_TEMPLATE/             # Mẫu Bug Report & Feature Request chuẩn hóa
│   └── PULL_REQUEST_TEMPLATE.md    # Checklist kiểm định trước khi gửi PR
├── .gitattributes                  # Chuẩn hóa LF đa hệ điều hành (SHA-256 build parity trên Windows/macOS/Linux)
├── scripts/
│   ├── build.py                    # Trình đóng gói mô-đun src/ -> assets/amadeus-app.html (--check CI)
│   ├── verify.py                   # Kiểm định cú pháp, build parity, 56 giọng JP/EN, <10 MiB & tính nhất quán tài liệu
│   ├── test_runtime.py             # Bộ 9 unit test Python chuẩn cho MCP Server & Hooks
│   ├── package_release.py          # Đóng gói bản phát hành .tar.gz / .zip kèm SHA256SUMS.txt
│   └── visual_test.py              # Bộ kiểm thử hồi quy hình ảnh & JS trực tiếp Chrome @2x (18 kịch bản, 280px–520px)
├── README.md / README.en.md        # Tài liệu chính (Tiếng Việt) & bản tóm tắt quốc tế (English)
├── CHANGELOG.md / NOTICE.md        # Nhật ký phát hành & phân tách phạm vi bản quyền
├── LICENSE / LICENSE-CONTENT       # Giấy phép PolyForm Noncommercial 1.0.0 & CC BY-NC 4.0
├── CONTRIBUTING.md / CODE_OF_CONDUCT.md / SECURITY.md
└── install.sh / install.ps1 / uninstall.sh / uninstall.ps1
```

</details>

---

## Bản quyền

Dự án gốc do **[@quochoangngo911-dev](https://github.com/quochoangngo911-dev)** thiết kế, xây dựng và duy trì độc lập theo **bộ đôi giấy phép phi thương mại hoàn toàn** (chi tiết tại [NOTICE.md](NOTICE.md)) và tuân thủ [Hiến chương Tôn trọng Nguyên tác](CODE_OF_CONDUCT.md):

- **Mã nguồn & Phần mềm** (`src/`, `*.py`, `*.html`, `*.js`, `*.css`, `*.json`, `*.sh`, `*.ps1`): **[PolyForm Noncommercial License 1.0.0](LICENSE)** (`PolyForm-Noncommercial-1.0.0`) — chỉ dành cho mục đích **phi thương mại** (nghiên cứu, học tập, sở thích cá nhân, tổ chức phi lợi nhuận).
- **Tài liệu, Sơ đồ, Ảnh minh họa & Đồ họa tự tạo** (`*.md`, `docs/`): **[Creative Commons Attribution-NonCommercial 4.0 International (`CC BY-NC 4.0`)](LICENSE-CONTENT)**.
- **Quyền sở hữu trí tuệ bên thứ ba:** Nhân vật *Makise Kurisu*, biểu tượng *Amadeus*, mỹ thuật gốc của *Huke*, giọng thoại của *Asami Imai* và nguyên tác *Steins;Gate / Steins;Gate 0* thuộc bản quyền hợp pháp của **MAGES. Inc., Chiyomaru Studio và Nitroplus**. Đây là dự án fan-made **100% phi thương mại**.

> Phiên bản tùy biến/Việt hóa (+ Local 4-bit Qwen3-TTS JP/EN/VI & Game Mode) dựa trên dự án gốc [amadeus-kurisu-antigravity](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity) của `quochoangngo911-dev`.
