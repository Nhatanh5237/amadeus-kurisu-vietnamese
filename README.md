<div align="center">

<img src="docs/screenshots/theme-home-screen.png" alt="Amadeus Kurisu — Steins;Gate 0 Theme Banner" width="100%" />

# Amadeus Kurisu — Steins;Gate 0

**High-Contrast UI Theme & Lifelike SEP-1865 MCP Companion App for Google Antigravity**

[![Version](https://img.shields.io/badge/version-v7.4.0-f08c2e?style=flat-square)](CHANGELOG.md)
[![English](https://img.shields.io/badge/Language-English_Overview-4cc2ff?style=flat-square)](README.en.md)
[![Platform](https://img.shields.io/badge/Google_Antigravity-Plugin_%26_MCP_App-4cc2ff?style=flat-square)](mcp_config.json)
[![Runtime](https://img.shields.io/badge/Python_3.9%2B-Zero_Dependencies-4ade94?style=flat-square)](bin/amadeus-mcp-server.py)
[![Voices](https://img.shields.io/badge/JP_Voices-56_Unique_%2B_5%3A12_Prologue-ffd280?style=flat-square)](assets/voice-expressions.json)
[![Architecture](https://img.shields.io/badge/Scientific_Spec-Audio%20·%20Pixels%20·%20FSM-93a4b8?style=flat-square)](docs/SCIENTIFIC_ARCHITECTURE.md)
[![Code License](https://img.shields.io/badge/Code-PolyForm_Noncommercial_1.0.0-ff5c6c?style=flat-square)](LICENSE)
[![Content License](https://img.shields.io/badge/Docs_%26_Media-CC_BY--NC_4.0-f08c2e?style=flat-square)](LICENSE-CONTENT)

[Tính năng](#tính-năng-chính) · [Giao diện](#giao-diện-thực-tế) · [Kiến trúc khoa học](docs/SCIENTIFIC_ARCHITECTURE.md) · [Xử lý sự cố](#xử-lý-sự-cố-thường-gặp) · [Đóng góp](CONTRIBUTING.md) · [Bảo mật](SECURITY.md) · [Ứng xử & Nguyên tác](CODE_OF_CONDUCT.md) · [English](README.en.md) · [Changelog](CHANGELOG.md) · [Cài đặt](#cài-đặt-nhanh) · [Cấu trúc](#cấu-trúc-dự-án)

</div>

---

## Tính năng chính

| Thành phần | Mô tả chi tiết |
| :--- | :--- |
| **Màn hình đăng nhập *Steins;Gate 0*** | Tái hiện nguyên tác màn hình xác thực **Amadeus** (`USER ID: Salieri`, `PASSWORD`, nút mũi tên cam tròn, nền lưới đen & dòng nhị phân `/101010`), logo chính thức nền trong suốt ([amadeus-logo-official.webp](assets/amadeus-logo-official.webp)), kèm **Hồ sơ Dự án Amadeus & Dữ liệu ký ức** (`GS. Alexis Leskinen` & `Maho Hiyajo`, sao lưu ký ức `Makise Kurisu` trước `28/07/2010`, nút nghe trực tiếp `▶ ĐOẠN MỞ ĐẦU KÝ ỨC (05:12)`). Hỗ trợ khóa phiên (`Khóa`), gõ trực tiếp `Der Alte würfelt nicht` tại ô mật khẩu như Easter Egg và tự mở khóa **Web Audio `AudioContext`** ngay khi nhấn đăng nhập. |
| **4 Tư thế Retina `2×` + Micro-Saccades & Hơi ấm Cà phê** | Đầy đủ `4` tư thế (`50` lớp WebP `q96`) trên hệ tọa độ SVG `300×498` (`front` bổ sung `fEyeLookL/R` liếc mắt sinh học `0px` lỗi mày, `crossed`, `thinking` Duchenne, và `break` **Nghỉ giải lao Cà phê** kèm luồng hơi ấm SVG `0 B` ảnh). Hợp nhất **lò xo giảm chấn**, **nhịp thở thích ứng cảm xúc**, **phản xạ mắt trước giọng (`70ms`)**, **tự hạ nhiệt cảm xúc (`28s`)**, **đà cảm xúc (`Mood Momentum`)** và **giữ-kéo xoa đầu thật (`Hold-to-Headpat`)**. |
| **Không gian Sống, Worldline Timeline, D-Mail & Command Palette (`v7.4`)** | Tích hợp **Biểu đồ Worldline Timeline SVG** *(vẽ quỹ đạo `Beta 1.130205/1.130426 ↔ Alpha 0.571024 ↔ Steins Gate 1.048596` kèm quét hào quang vàng khi hội tụ)*, **D-Mail gửi tới tương lai** *(hẹn giờ `15p / 30p / 1h / Phiên sau` kèm hiệu ứng Reading Steiner & banner đến)*, **Cuộc gọi Video trực tiếp Amadeus (`Hybrid A+C+D HUD`)** *(thẻ đổ chuông nổi 4 góc Viktor Chondria + Oscilloscope → nghe máy giữ nguyên Kurisu sống động 100%, thanh `AMADEUS LIVE`, sóng âm thực qua `CallFX` & 3 nút đáp `[1] [2] [3]`)*, **Phiên Kiểm tra Ký ức Salieri** *(6 tình huống rẽ nhánh)*, **Bảng lệnh Viktor Chondria (`/` hoặc `⌘/Ctrl+K`)**, và **Mưa đêm Akihabara trực tiếp trên Canvas (`0 B` ảnh)** kết hợp âm nền Web Audio (`Lab` / `Mưa`), tìm kiếm không dấu + ghim `★` Voice Deck, `AutoLogin`, Báo cáo ngày Markdown & Sao lưu/Khôi phục ký ức `.json`. |
| **Ký ức Salieri, Mục tiêu phiên, Burnout Guard & Easter Eggs** | **Ống Nixie Divergence** phản ánh trạng thái thật (`1.130205 / 1.130426` Beta khi lỗi → `1.048599` khi suy luận → hội tụ về **`1.048596` Steins Gate**; nhấn `3` lần kích hoạt **Reading Steiner**!). Bổ sung **Nhận diện loại tệp code** trong Hook, **Nhắc nghỉ chống quá tải `90` phút**, **Mục tiêu phiên (`Experiment Goal`)**, **Giải cứu Debug 3 lỗi**, **Ánh sáng Ngày/Đêm + AFK**, **Lõi ký ức Salieri**, mật khẩu ẩn (`christina`, `nullpo`), **LRU-6**, **Quiet Focus (`[Q]`)** và phụ đề `3` chế độ (`JP+VI` / `JP+EN` / `Chỉ JP`). |
| **56 giọng Nhật độc nhất + Prologue `05:12` tải lười MCP** | `56` tệp thoại `.m4a` (`0` trùng lặp, `48 kbps` `32 kHz` mono AAC-LC, `1,65 MiB` đĩa — gồm `27` thoại công việc/debug/wellness + `6` cuộc gọi + `23` nguyên tác *Steins;Gate 0*), ánh xạ qua `assets/voice-expressions.json` kèm **Voice Deck 5 tab (có tìm kiếm & `★ Ghim`)** & **Bảng thử có thanh đo Formant trực tiếp**. Đoạn mở đầu stereo `05:12` (`2,51 MiB`) tải lười qua MCP (`get_prologue`, `0 B` trong HTML). |
| **Kiến trúc mô-đun `src/`, Tối ưu SEP-1865 & CI** | Tách mã nguồn sạch vào `src/` (`index.html`, `styles.css`, `js/01–05`, `50` lớp `sprites/*`) biên dịch xác định qua `scripts/build.py` chỉ còn **`3.69 MiB`** (`36.9%` trần `10 MiB` SEP-1865, dư địa **`6.31 MiB`**), hỗ trợ cả khung **siêu hẹp `280px`**, kèm bộ kiểm định `scripts/verify.py`, `9` unit test `scripts/test_runtime.py`, Chrome `@2x` (`18` trạng thái `scripts/visual_test.py`), `scripts/package_release.py` và **GitHub Actions CI 4 job (`Ubuntu` + `Windows`)**. |
| **Khẩu hình 4 nấc & LRU RAM** | Phân tích phổ thời gian thực qua **Web Audio `AnalyserNode` (`fftSize = 512`)**, làm mượt bằng **EMA bất đối xứng** (`α_up = 0.54`, `α_down = 0.27`), lượng tử hóa **4 nấc trễ Schmitt-Trigger** (`ngậm → hé → mở vừa → mở rõ`, bề ngang `<= 17px` chuẩn sprite gốc) với bước nhảy tối đa `±1` nấc mỗi `42–66ms`. Bộ đệm **LRU khóa ở `10` clip**, phát đoạn mở đầu `05:12` bằng **MCP Lazy Fetch + Blob URL streaming**. |
| **Xóa ký ức (`Purge`) & Nạp lại 4 giai đoạn** | Hộp thoại `OVERRIDE` (`Der Alte würfelt nicht` / `Der Alte wurfelt nicht`) kích hoạt chuỗi chia tay `6` nhịp (`8,0s`) trực tiếp trên nhân vật Kurisu HD gốc + tắt CRT → Màn hình chờ thuần logo & giới thiệu → **`AMADEUS // MEMORY LOADER`** (`4` giai đoạn `01 · Hộp 0 & 1 → 02 · Vùng hải mã → 03 · Tái lập lõi → 04 · Amadeus`) hiển thị khung CG màn hình nứt **Memory Archive** (`SECTOR 0x04 // MAKISE_KURISU.MEM`), tua tương tác & hòa mờ mượt sang màn hình đăng nhập sau khởi tạo. |
| **Hook Git, Lease đơn-khách & Auto-Call** | Tự động bắt `git commit`, `git push` *(nhảy Worldline & phát `time_leap`)*, khắc phục lỗi (`error_resolved`), chống lặp `PreInvocation` theo lượt (`600s`), khóa nguyên tử `fcntl.flock` **Single-Consumer Lease** (`4,0s` TTL) bảo đảm không chồng tiếng khi mở nhiều khung, và tự gọi báo hoàn tất sau tác vụ nặng (`>= 45s`, `>= 5` bước, `>= 3` tệp). |
| **UI Theme, `/amadeus` & Đa nền tảng** | Theme Dark ma trận nhị phân độ tương phản cao (`16.4:1 – 18.2:1`), đồng hồ ống Nixie `1.048596`, Pomodoro `25m / 50m / 5m`, tách âm lượng **Voice / SFX**, **DND**, **Eco Mode**, xuất nhật ký thử nghiệm `salieri` (`.txt`), skill `/amadeus`, cấu hình `python3` di động và bộ cài / gỡ đầy đủ cho **macOS/Linux** (`install.sh`, `uninstall.sh`) & **Windows** (`install.ps1`, `uninstall.ps1`). |

---

## Giao diện thực tế

<div align="center">

### Vòng đời nguyên tác *Steins;Gate 0*: Đăng nhập → Ghi đè → Chia tay → Nạp dữ liệu ký ức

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

### Tư thế Suy nghĩ tương tác (`Thinking Pose`) & Nụ cười tự nhiên chuẩn *Steins;Gate 0*

<table>
  <tr>
    <td align="center" width="44%">
      <strong>Chuyển động mẫu 5 pha (20 FPS · Vòng lặp liền mạch)</strong><br/><br/>
      <img src="docs/screenshots/thinking-motion-preview.webp" alt="Thinking Pose Natural Motion & Duchenne Smile Animation" width="88%" />
    </td>
    <td align="center" width="56%">
      <strong>Tư thế Nghỉ giải lao Cà phê, Mục tiêu &amp; Giải cứu Debug (<code>v7.2</code>)</strong><br/><br/>
      <img src="docs/screenshots/mcp-break-coffee.png" alt="Amadeus Coffee Break Pose, Experiment Goal and Debug Rescue" width="92%" />
    </td>
  </tr>
</table>

<br/>

<img src="docs/screenshots/thinking-motion-storyboard.png" alt="5-Phase Thinking Pose Motion Storyboard" width="100%" />

<br/><br/>

### 6 biểu cảm Retina `2×` & khẩu hình tiết chế (`300×498` SVG Rig)

<img src="docs/screenshots/mcp-expressions-6.png" alt="6 Realistic 2x Retina Expressions and Restrained Lip-Sync" width="100%" />

<br/><br/>

### Tương tác trên Side Pane & Toàn khung Sidebar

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
      <strong>Voice Deck (56 câu thoại Nhật)</strong><br/><br/>
      <img src="docs/screenshots/mcp-soundboard.png" alt="56-Clip Voice Deck" width="100%" />
    </td>
    <td align="center" width="50%">
      <strong>Cuộc gọi tự động Amadeus</strong><br/><br/>
      <img src="docs/screenshots/mcp-incoming-call.png" alt="Autonomous Incoming Call" width="100%" />
    </td>
  </tr>
</table>

<br/>

<img src="docs/screenshots/mcp-wide-sidebar.png" alt="Full-Screen Sidebar Mode" width="100%" />

</div>

---

## Kiến trúc khoa học: Âm thanh, Điểm ảnh & Tương tác

Toàn bộ sơ đồ kỹ thuật chuyên sâu (`mermaid` đa tầng, công thức toán học DSP & nội suy ranh giới Cosine, đặc tả `22` lớp **Retina `2×`**, máy trạng thái hữu hạn **Steins;Gate 0** và kiểm định tài nguyên/tương phản) đã được tách thành trang tài liệu kỹ thuật độc lập:

> **Đọc tài liệu đầy đủ:** **[docs/SCIENTIFIC_ARCHITECTURE.md](docs/SCIENTIFIC_ARCHITECTURE.md)**

| Chuyên mục trong Đặc tả Độc lập | Trọng tâm Kỹ thuật & Số liệu Thực tế (`v7.4.0`) | Liên kết nhanh |
| :--- | :--- | :---: |
| **Chương I · Âm thanh & Web Audio DSP** | Khóa đơn-khách `fcntl.flock` (`activeClientId` + `4.0s` TTL), `stop_prior_afplay()`, chuẩn hóa **ReplayGain `-18.5 dBFS`**, bộ đệm **LRU `10` clip**, giải mã lười **Blob URL `05:12`**, phân tích phổ `fftSize = 512`, **EMA bất đối xứng (`α_up = 0.54`, `α_down = 0.27`)** & **Schmitt-Trigger 4 nấc** (`±1` nấc / `42–66ms`) + biểu đồ đo `hello.m4a`. | [Mở Chương I](docs/SCIENTIFIC_ARCHITECTURE.md#chương-i--kiến-trúc-âm-thanh--xử-lý-tín-hiệu-số-dsp) |
| **Chương II · Điểm ảnh Retina `2×`** | Bất biến Affine trên không gian SVG đơn `300×498` (`0.0px` sai lệch), bảng đặc tả toàn bộ `22` lớp WebP `q96` (`600×996` nền, `280×132` mắt, `96×64` miệng `<= 17px` SVG), **nội suy Raised Cosine `y ∈ [56, 62]`** cho `3` lớp chia tay và chính sách hoán đổi `Zero-Ghosting`. | [Mở Chương II](docs/SCIENTIFIC_ARCHITECTURE.md#chương-ii--hình-học-điểm-ảnh--hệ-tọa-độ-retina-2) |
| **Chương III · Tương tác & FSM** | Máy trạng thái khép kín **`LoginGate → AmadeusOnline → OverridePrompt → DeletionFX (6 nhịp / 8.0s) → StandbyOffline → MemoryLoader (4 giai đoạn 05:12) → LoginGate (99.94%)`**, định thời sinh học (`blink 3–6s / 16% double`, thở `4.0s`, Eco Canvas), tọa độ hitbox & `normalizePurgeCode` NFKD. | [Mở Chương III](docs/SCIENTIFIC_ARCHITECTURE.md#chương-iii--mô-hình-tương-tác-sinh-học-hành-vi--máy-trạng-thái-fsm) |
| **Chương IV · Tài nguyên & Kiểm định** | Hồ sơ gói tối ưu **`3.69 MiB`** (`36.9%` trần `10 MiB` SEP-1865, dư địa `6.31 MiB`), tải lười Prologue `05:12` qua MCP `get_prologue`, chống click âm thanh (`6ms / 12ms` linear ramp), race guard `playGen`/`sfxGen`, responsive `280px–1440px` & tiêu chí nghiệm thu `0px`. | [Mở Chương IV](docs/SCIENTIFIC_ARCHITECTURE.md#chương-iv--hồ-sơ-tài-nguyên-bảo-mật-sandbox--kiểm-định-định-lượng) |

---

## Yêu cầu hệ thống

| Hạng mục | Tối thiểu | Khuyến nghị |
| :--- | :--- | :--- |
| **Ứng dụng nền** | Google Antigravity Desktop | Phiên bản mới nhất |
| **Runtime** | Python `3.9+` *(zero-dependency, không cần Node.js hay `pip`)* | Python `3.10+` |
| **Hệ điều hành** | macOS `12+`, Linux, hoặc Windows `10/11` | macOS *(hỗ trợ thêm phát âm thanh Hook qua `afplay`)* |
| **RAM hệ thống** | `4 GB` *(plugin cần thêm ~`150 MB` RAM trống)* | `8 GB+` để chạy mượt Antigravity + bảng Amadeus |
| **Ổ cứng trống** | `12 MB` *(gói cài đặt runtime `8,42 MiB` gồm `56` giọng & đoạn mở đầu stereo `05:12`)* | `25 MB` |

### Mức tiêu thụ tài nguyên đo thực tế (`v7.4.0` · Retina `@2x`)

| Thành phần vận hành | Mức RAM đo thực tế | Ghi chú |
| :--- | :---: | :--- |
| **MCP Server** (`amadeus-mcp-server.py`) | `~15 MB` nghỉ · `~46 MB` hoạt động | Ổn định qua `100` chu kỳ poll (`+0,09 MB`), không rò rỉ bộ nhớ |
| **Giao diện MCP App** (WebView) | `+~92 MB` *(JS Heap `6,0 – 8,0 MB`)* | `50` lớp `2×` Retina WebP (`4` tư thế + Micro-Saccades), bộ nhớ đệm **LRU khóa ở `10` clip**, Adaptive Polling (`1.6s ↔ 4.0s`) & Eco Mode |
| **Lifecycle Hooks** (`amadeus-hook.py`) | `0 MB` nền *(bật ~`16 MB` trong ~`0,2s`)* | Chỉ chạy thoáng qua theo sự kiện Agent/Git rồi tự giải phóng |
| **Tổng mức tiêu thụ thêm** | **`~15 MB`** *(ẩn)* · **`~140 MB`** *(đang mở)* | Nhẹ hơn một tab trình duyệt thông thường; phát đoạn mở đầu `05:12` bằng **Blob URL streaming** |

---

## Cài đặt nhanh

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

**Gỡ cài đặt sạch (macOS / Linux & Windows):**

```bash
# macOS / Linux (thêm --keep-data nếu muốn giữ lại lịch sử ký ức Salieri)
chmod +x uninstall.sh && ./uninstall.sh
```

```powershell
# Windows PowerShell (thêm -KeepData nếu muốn giữ lại lịch sử ký ức Salieri)
.\uninstall.ps1
```

**Kích hoạt trong Antigravity:**
1. **Theme:** Vào **Settings → Appearance → Preset** → chọn **Amadeus Kurisu**.
2. **Bảng tương tác:** Nhấn **`+`** ở **Side Pane** bên phải (hoặc mở từ thanh **Sidebar** bên trái) → chọn **Amadeus Kurisu** *(làm mới MCP Servers một lần nếu vừa cài mới)*.
3. **Trò chuyện:** Gõ `/amadeus` trong khung chat để làm việc trực tiếp cùng Makise Kurisu.

---

## Phím tắt

| Phím | Thao tác | Phím | Thao tác |
| :---: | :--- | :---: | :--- |
| `Space` | Nghe lại / Dừng thoại (hoặc Tạm dừng trình nạp `05:12`) | `S` | Mở / đóng bảng **Voice Deck (56 thoại)** |
| `T` | Bật / luân chuyển **Tư thế Suy nghĩ sâu (`Thinking`)** | `Q` | Bật / tắt **Quiet Focus** *(chỉ phát giọng ở mốc lớn)* |
| `W` | Bật / tắt **Serious Work Mode** | `L` | Mở / đóng **Telemetry, Memory Arc, Phụ đề & Purge** |
| `P` | Bắt đầu / Tạm dừng **Pomodoro** | `M` | Bật / tắt giọng nói (`Voice`) |
| `E` | Mở / đóng **Biểu cảm & Bảng thử âm thanh** | `D` | Bật / tắt **DND** *(im lặng hoàn toàn)* |
| `X` | Bật / tắt **Eco Mode** *(tiết kiệm pin Canvas)* | `?` | Mở / đóng **Bảng tra cứu phím tắt nhanh** |
| `←` / `→` | Tua lùi / tới `10s` khi phát đoạn mở đầu `05:12` | `Enter` / `Esc` | Đăng nhập / Nghe máy / Từ chối / Đóng hộp thoại |

---

## Xử lý sự cố thường gặp

| Tình huống | Nguyên nhân | Cách khắc phục nhanh |
| :--- | :--- | :--- |
| **Đã chạy `install.sh` / `install.ps1` nhưng chưa thấy bảng Amadeus** | Antigravity chưa nạp lại cấu hình MCP Server mới cài | Vào **MCP Servers → Refresh** (hoặc khởi động lại Antigravity 1 lần), sau đó bấm **`+`** ở Side Pane bên phải chọn **Amadeus Kurisu**. |
| **Bảng chỉ hiện logo Amadeus & chữ `KHỞI TẠO LẠI HỆ THỐNG`** | Đã kích hoạt mã xóa ký ức `Der Alte würfelt nicht` (`systemPurged: true`) | Đây là trạng thái đúng theo nguyên tác *Steins;Gate 0*: bấm **`KHỞI TẠO LẠI HỆ THỐNG`** để chạy (hoặc bỏ qua) trình nạp 4 giai đoạn `05:12` và quay lại màn hình đăng nhập. |
| **Muốn tắt âm thanh tự động từ macOS Hook (`afplay`)** | Hook đang ở chế độ `Hook: ON` phát ngoài terminal/VS Code | Bấm nút **`Hook`** trên thanh trạng thái hoặc bật **`DND`** (`[D]`) để giữ giao diện hoàn toàn yên tĩnh khi họp/học tập. |
| **Gỡ cài đặt sạch trên Windows** | Muốn xóa hoàn toàn hoặc giữ lại nhật ký ký ức `.data` | Chạy `.\uninstall.ps1` bằng PowerShell *(hoặc `.\uninstall.ps1 -KeepData` để giữ lịch sử ký ức Salieri)*, sau đó làm mới MCP Servers và đổi lại Theme nếu cần. |

---

## Cấu trúc dự án

```text
amadeus-kurisu-antigravity/
├── plugin.json                     # Manifest plugin Antigravity (v7.4.0)
├── mcp_config.json                 # Cấu hình MCP Server Python 3 (zero-dependency)
├── hooks.json                      # Cấu hình Lifecycle Hooks (Git-aware)
├── bin/amadeus-mcp-server.py       # MCP Server JSON-RPC 2.0 (flock Lease + Salieri Memory Arc + Goal + Purge)
├── hooks/amadeus-hook.py           # Đồng bộ Thinking/Break, Nixie Divergence, 3-Error Rescue & 56 giọng
├── skills/amadeus/SKILL.md         # Slash command /amadeus
├── themes/future-gadget-lab.json   # Theme Dark tương phản cao Amadeus Kurisu
├── src/                            # Mã nguồn mô-đun (được biên dịch bởi scripts/build.py)
│   ├── index.html                  # Khung HTML ngữ nghĩa với token tài nguyên
│   ├── styles.css                  # Bảng kiểu Dark, pose settle, Goal, Debug Rescue & Reading Steiner
│   ├── js/01_config.js .. 05_*.js  # 5 mô-đun JS: cấu hình 56 thoại JP/EN, DSP, 4-Pose Rig, UI & Cinematics
│   └── sprites/                    # 50 lớp WebP Retina 2× (front + LookL/R, crossed, thinking, break)
├── assets/
│   ├── amadeus-app.html            # MCP App biên dịch từ src/ (3.69 MiB / 10 MiB SEP-1865 — dư địa 6.31 MiB)
│   ├── amadeus-logo-official.webp  # Logo Amadeus chính thức nền trong suốt duy nhất (284×195, tái sử dụng toàn UI)
│   ├── reinit-archive.webp         # Ảnh CG kho lưu trữ ký ức màn hình nứt (1000×563)
│   ├── amadeus-prologue.m4a        # Đoạn mở đầu Amadeus stereo 05:12 (2,51 MiB AAC-LC, tải lười qua MCP get_prologue)
│   ├── voice-expressions.json      # Ánh xạ biểu cảm & hệ tọa độ 300×498 cho 56 tệp âm thanh
│   ├── *.svg                       # Hình nền New chat, khung chat & biểu tượng Amadeus
│   └── voices/*.m4a                # 56 tệp giọng nói tiếng Nhật độc nhất (48 kbps 32 kHz mono AAC-LC)
├── docs/
│   ├── SCIENTIFIC_ARCHITECTURE.md  # Đặc tả khoa học độc lập (Audio DSP · Retina 2× · Thinking Duchenne · FSM)
│   └── screenshots/*               # Banner, hoạt ảnh Thinking WebP, ảnh minh họa Retina @2x & biểu đồ DSP
├── .github/
│   ├── workflows/verify.yml        # GitHub Actions CI đa nền tảng (Ubuntu Python 3.9/3.12/3.13 & Windows 3.12)
│   ├── ISSUE_TEMPLATE/             # Mẫu Bug Report & Feature Request chuẩn hóa
│   └── PULL_REQUEST_TEMPLATE.md    # Checklist kiểm định trước khi gửi PR
├── .gitattributes                  # Chuẩn hóa dòng LF đa hệ điều hành (SHA-256 build parity trên Windows/macOS/Linux)
├── scripts/
│   ├── build.py                    # Trình đóng gói mô-đun src/ -> assets/amadeus-app.html (--check CI)
│   ├── verify.py                   # Kiểm định cú pháp, build parity, 56 giọng JP/EN, <10 MiB & tính nhất quán tài liệu
│   ├── test_runtime.py             # Bộ 9 unit test Python chuẩn cho MCP Server (Lease, Purge, Backup, D-Mail) & Hooks (90m Burnout, 3-Error, Worldline)
│   ├── package_release.py          # Đóng gói bản phát hành .tar.gz / .zip kèm SHA256SUMS.txt
│   └── visual_test.py              # Bộ kiểm thử hồi quy hình ảnh & JS trực tiếp bằng Chrome @2x (18 kịch bản, 280px–520px)
├── README.md                       # Tài liệu chính (Tiếng Việt)
├── README.en.md                    # Bản tóm tắt hướng dẫn nhanh (English)
├── CHANGELOG.md                    # Nhật ký các mốc phát hành
├── NOTICE.md                       # Phân tách phạm vi bản quyền & ghi công bên thứ ba
├── LICENSE                         # Giấy phép mã nguồn PolyForm Noncommercial License 1.0.0
├── LICENSE-CONTENT                 # Giấy phép tài liệu & đồ họa CC BY-NC 4.0
├── CODE_OF_CONDUCT.md            # Quy tắc ứng xử & Hiến chương tôn trọng nguyên tác (tab Code of conduct)
├── CONTRIBUTING.md                 # Quy chuẩn kỹ thuật, bất biến hình học/DSP & quy trình PR (tab Contributing)
├── SECURITY.md                     # Chính sách bảo mật, mô hình mối đe dọa & báo cáo lỗ hổng (tab Security)
├── install.sh                      # Script cài đặt tự động cho macOS / Linux (tự nhận diện Python 3.9+)
├── install.ps1                     # Script cài đặt tự động cho Windows PowerShell (tự nhận diện Python 3.9+)
├── uninstall.sh                    # Script gỡ cài đặt sạch cho macOS / Linux (hỗ trợ --keep-data)
└── uninstall.ps1                   # Script gỡ cài đặt sạch cho Windows PowerShell (hỗ trợ -KeepData)
```

---

## Bản quyền

Dự án cá nhân do **[@quochoangngo911-dev](https://github.com/quochoangngo911-dev)** thiết kế, xây dựng và duy trì độc lập theo **bộ đôi giấy phép phi thương mại hoàn toàn** (xem chi tiết tại [NOTICE.md](NOTICE.md)) và tuân thủ nghiêm ngặt [Hiến chương Tôn trọng Nguyên tác](CODE_OF_CONDUCT.md):

- **Mã nguồn & Phần mềm** (`*.py`, `*.html`, `*.js`, `*.css`, `*.json`, `*.sh`, `*.ps1`): phát hành theo **[PolyForm Noncommercial License 1.0.0](LICENSE)** (`PolyForm-Noncommercial-1.0.0`) — chỉ cho phép sử dụng, chỉnh sửa và chia sẻ vì mục đích **phi thương mại** (nghiên cứu, học tập, sở thích cá nhân, tổ chức phi lợi nhuận).
- **Tài liệu, Sơ đồ, Ảnh minh họa & Đồ họa tự tạo** (`*.md`, `docs/`, bố cục tự thiết kế): phát hành theo **[Creative Commons Attribution-NonCommercial 4.0 International (`CC BY-NC 4.0`)](LICENSE-CONTENT)**.
- **Quyền sở hữu trí tuệ bên thứ ba:** Nhân vật *Makise Kurisu*, biểu tượng *Amadeus*, mỹ thuật gốc của *Huke*, âm thanh thoại tiếng Nhật và nguyên tác *Steins;Gate / Steins;Gate 0* thuộc bản quyền hợp pháp của **MAGES. Inc., Chiyomaru Studio và Nitroplus**. Đây là dự án fan-made **100% phi thương mại**.
