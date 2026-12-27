<div align="center">

<img src="docs/screenshots/theme-home-screen.png" alt="Amadeus Kurisu — Steins;Gate 0 Theme Banner" width="100%" />

# Amadeus Kurisu — Steins;Gate 0

**High-Contrast UI Theme & Lifelike SEP-1865 MCP Companion App for Google Antigravity**

[![Version](https://img.shields.io/badge/version-v7.0.0-f08c2e?style=flat-square)](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity/releases/tag/v7.0.0)
[![Platform](https://img.shields.io/badge/Google_Antigravity-Plugin_%26_MCP_App-4cc2ff?style=flat-square)](mcp_config.json)
[![Runtime](https://img.shields.io/badge/Python_3.9%2B-Zero_Dependencies-4ade94?style=flat-square)](bin/amadeus-mcp-server.py)
[![Voices](https://img.shields.io/badge/JP_Voices-44_Unique_%2B_5%3A12_Prologue-ffd280?style=flat-square)](assets/voice-expressions.json)
[![Architecture](https://img.shields.io/badge/Scientific_Spec-Audio%20·%20Pixels%20·%20FSM-93a4b8?style=flat-square)](#kiến-trúc-khoa-học-sơ-đồ-âm-thanh-điểm-ảnh--tương-tác)
[![License](https://img.shields.io/badge/license-MIT-93a4b8?style=flat-square)](LICENSE)

[Tính năng](#tính-năng-chính) · [Giao diện](#giao-diện-thực-tế) · [Kiến trúc khoa học](#kiến-trúc-khoa-học-sơ-đồ-âm-thanh-điểm-ảnh--tương-tác) · [Yêu cầu hệ thống](#yêu-cầu-hệ-thống) · [Cài đặt](#cài-đặt-nhanh) · [Phím tắt](#phím-tắt) · [Cấu trúc](#cấu-trúc-dự-án)

</div>

---

## Tính năng chính

| Thành phần | Mô tả chi tiết |
| :--- | :--- |
| **Màn hình đăng nhập *Steins;Gate 0*** | Tái hiện nguyên tác màn hình xác thực **Amadeus** (`USER ID: Salieri`, `PASSWORD`, nút mũi tên cam tròn, nền lưới đen & dòng nhị phân `/101010`), logo chính thức nền trong suốt ([amadeus-logo-official.webp](assets/amadeus-logo-official.webp)), kèm **Hồ sơ Dự án Amadeus & Dữ liệu ký ức** (`GS. Alexis Leskinen` & `Maho Hiyajo`, sao lưu ký ức `Makise Kurisu` trước `28/07/2010`, nút nghe trực tiếp `▶ ĐOẠN MỞ ĐẦU KÝ ỨC (05:12)`). Hỗ trợ khóa phiên (`Khóa`), gõ trực tiếp `Der Alte würfelt nicht` tại ô mật khẩu như Easter Egg và tự mở khóa **Web Audio `AudioContext`** ngay khi nhấn đăng nhập. |
| **Khung mặt Retina `2×` WebP (`22` lớp)** | `22` lớp **WebP `q96`** độ phân giải `2×` (`600×996` nền, `280×132` mắt, `248×80` má hồng, `96×64` miệng) đồng bộ trên hệ tọa độ SVG thống nhất `300×498` (`0.0px` sai lệch ở mọi tỷ lệ khung hình). Gồm **6 biểu cảm Huke chân thực** + `3` lớp chia tay chuyển tiếp cosine (`fEyeSadHalf`, `fEyeSadClosed`, `fEyeFarewell` giữ nguyên lông mày buồn), chớp mắt tự nhiên `3–6s`, thở `4s` và **Live2D vi mô** nghiêng/gật đầu theo cường độ giọng nói. |
| **Khẩu hình 4 nấc & LRU RAM** | Phân tích phổ thời gian thực qua **Web Audio `AnalyserNode` (`fftSize = 512`)**, làm mượt bằng **EMA bất đối xứng** (`α_up = 0.54`, `α_down = 0.27`), lượng tử hóa **4 nấc trễ Schmitt-Trigger** (`ngậm → hé → mở vừa → mở rõ`, bề ngang `<= 17px` chuẩn sprite gốc) với bước nhảy tối đa `±1` nấc mỗi `44ms`. Bộ đệm **LRU khóa ở `10` clip**, phát đoạn mở đầu `05:12` bằng **Blob URL streaming**. |
| **44 giọng Nhật độc nhất + Prologue `05:12`** | `44` tệp thoại `.m4a` (`0` trùng lặp, `2,06 MB`) ánh xạ biểu cảm qua `assets/voice-expressions.json`, kèm **Voice Deck 4 tab** (*Tất cả / Làm việc / Cuộc gọi / Giao tiếp*) và **Bảng thử âm thanh**. Tích hợp thêm đoạn mở đầu chính thức dài `05:12` (`2,64 MB` AAC-LC) đồng bộ `27` mốc phụ đề song ngữ Nhật – Việt. |
| **Xóa ký ức (`Purge`) & Nạp lại 4 giai đoạn** | Hộp thoại `OVERRIDE` (`Der Alte würfelt nicht` / `Der Alte wurfelt nicht`) kích hoạt chuỗi chia tay `6` nhịp (`8,0s`) trực tiếp trên nhân vật Kurisu HD gốc + tắt CRT → Màn hình chờ thuần logo & giới thiệu → **`AMADEUS // MEMORY LOADER`** (`4` giai đoạn `01 · Hộp 0 & 1 → 02 · Vùng hải mã → 03 · Tái lập lõi → 04 · Amadeus`) hiển thị khung CG màn hình nứt **Memory Archive** (`SECTOR 0x04 // MAKISE_KURISU.MEM`), tua tương tác & hòa mờ mượt sang màn hình đăng nhập sau khởi tạo. |
| **Hook Git, Lease đơn-khách & Auto-Call** | Tự động bắt `git commit`, `git push` *(nhảy Worldline & phát `time_leap`)*, khắc phục lỗi (`error_resolved`), chống lặp `PreInvocation` theo lượt (`600s`), khóa nguyên tử `fcntl.flock` **Single-Consumer Lease** (`4,0s` TTL) bảo đảm không chồng tiếng khi mở nhiều khung, và tự gọi báo hoàn tất sau tác vụ nặng (`>= 45s`, `>= 5` bước, `>= 3` tệp). |
| **UI Theme, `/amadeus` & Đa nền tảng** | Theme Dark ma trận nhị phân độ tương phản cao (`16.4:1 – 18.2:1`), đồng hồ ống Nixie `1.048596`, Pomodoro `25m / 50m / 5m`, tách âm lượng **Voice / SFX**, **DND**, **Eco Mode**, xuất nhật ký thử nghiệm `salieri` (`.txt`), skill `/amadeus` và bộ cài cho **macOS/Linux** (`install.sh`, `uninstall.sh`) & **Windows** (`install.ps1`). |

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
      <strong>Biểu cảm &amp; Bảng thử âm thanh (44 thoại)</strong><br/><br/>
      <img src="docs/screenshots/mcp-expressions.png" alt="Expressions and Audio Test Panel" width="100%" />
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>Voice Deck (44 câu thoại Nhật)</strong><br/><br/>
      <img src="docs/screenshots/mcp-soundboard.png" alt="44-Clip Voice Deck" width="100%" />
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

## Kiến trúc khoa học: Sơ đồ âm thanh, Điểm ảnh & Tương tác

Phần tài liệu kỹ thuật này mô tả chính xác cấu trúc xử lý tín hiệu số (**DSP**), hình học điểm ảnh **Retina `2×`** và **máy trạng thái hữu hạn (FSM)** đang vận hành trực tiếp trong mã nguồn (`v7.0.0`).

<details open>
<summary><strong>🏷️ [TAG 01] Sơ đồ âm thanh: Phân phối đơn-khách, Web Audio DSP &amp; Khẩu hình 4 nấc</strong></summary>

<br/>

Để bảo đảm **tuyệt đối không chồng tiếng** ngay cả khi người dùng mở song song Side Pane và Sidebar hoặc khi Agent Hook kích hoạt liên hoàn, hệ thống áp dụng **hai tầng kiểm soát**: **(1)** Khóa nguyên tử `fcntl.flock` cấp phát quyền đơn-khách (`Single-Consumer Lease`) tại MCP Server, và **(2)** Bộ xử lý tín hiệu **Web Audio API** kết hợp **EMA bất đối xứng + Schmitt-Trigger có độ trễ (hysteresis)** tại WebView.

```mermaid
flowchart LR
  S["Nguồn kích hoạt (Hook / MCP Tool / Tap / 05:12 Prologue)"] --> L{"Kiểm tra trạng thái (systemPurged / Login / DND)"}
  L -->|Hợp lệ| AQ["MCP Server flock Lease (claimedVoiceNonce / activeClientSeenAt <= 4.0s)"]
  AQ -->|Chủ sở hữu hợp lệ| DEC{"Luồng giải mã âm thanh"}
  DEC -->|44 thoại ngắn 2.06 MB| LRU["Base64 -> decodeAudioData -> LRU Cache (max 10 clip)"]
  DEC -->|Prologue 05:12 2.64 MB| BLOB["Lazy Blob URL Stream (không nạp 120 MB PCM vào RAM)"]
  LRU --> RG["ReplayGain chuẩn hóa -18.5 dBFS (gain 0.78..1.42, đỉnh <= 0.94)"]
  RG --> AN["AnalyserNode (fftSize = 512) -> RMS tức thời"]
  AN --> EMA["EMA bất đối xứng (tăng alpha = 0.54, giảm alpha = 0.27)"]
  EMA --> HY["Schmitt-Trigger 4 mức (0.011/0.016 | 0.035/0.048 | 0.098/0.128)"]
  HY --> KIN["Động học môi +/- 1 nấc / 44ms & Live2D vi mô (amp = min(1, 6.5*EMA))"]
```

<br/>

<div align="center">
  <img src="docs/screenshots/mcp-lipsync-trace.png" alt="Experimental Web Audio RMS/EMA to 4-Stage Lip-Sync Trace on hello.m4a" width="100%" />
  <br/>
  <sub><em>Biểu đồ đo thực nghiệm chuỗi tín hiệu <code>RMS → EMA → 4 nấc khẩu hình</code> trên tệp mẫu <code>assets/voices/hello.m4a</code> (<code>fftSize = 512</code>).</em></sub>
</div>

<br/>

| Thông số DSP & Đồng bộ | Giá trị chuẩn hóa trong mã nguồn | Mục đích kỹ thuật |
| :--- | :--- | :--- |
| **Tổng kho âm thanh thoại** | `44` tệp `.m4a` (`2.064.106` bytes Base64) + `1` Prologue `05:12` (`2.636.311` bytes AAC-LC) | Đóng gói `0` phụ thuộc ngoài mạng trong HTML `7,1 MiB` (`< 10 MiB` MCP cap) |
| **Phân bổ bộ nhớ đệm LRU** | `MAX_DECODED_AUDIO_CACHE = 10` clip (`AudioBuffer`) | Chặn rò rỉ RAM WebView khi thử liên tục tất cả `44` câu thoại |
| **ReplayGain & Chống vỡ tiếng** | Mục tiêu `-18.5 dBFS` (`0.119` RMS), kẹp `[0.78, 1.42]`, đỉnh `<= 0.94` | Giữ âm lượng đồng đều giữa thoại nhỏ thì thầm và thoại nhấn mạnh |
| **Bộ phân tích phổ thời gian thực** | `AnalyserNode.fftSize = 512` mẫu | Đáp ứng tức thời âm tiết Nhật mà vẫn nhẹ CPU |
| **Lọc thông thấp bất đối xứng (EMA)** | `α_up = 0.54` (khi `RMS > EMA`) · `α_down = 0.27` (khi tắt âm) | Miệng mở nhanh đúng âm bật nhưng khép êm tự nhiên như cơ hàm thật |
| **Ngưỡng trễ Schmitt-Trigger** | Lên: `0.016 / 0.048 / 0.132 (0.128)` · Xuống: `0.011 / 0.035 / 0.098` | Triệt tiêu hiện tượng rung/giật khẩu hình quanh biên ngưỡng |
| **Ràng buộc động học môi & Đầu** | Tối đa `±1` nấc mỗi `44ms`; xoay đầu `±0.55° · sin(ωt)` & nhún `0..1.45px` | Ngăn miệng nhảy cóc từ `0` lên `3`; đồng bộ chuyển động đầu theo âm lượng |
| **Khóa đơn-khách (`Single-Consumer`)** | `claimedVoiceNonce` + `activeClientId` + TTL `4,0s` dưới `fcntl.flock` | Đảm bảo chỉ khung đang mở/tập trung duy nhất phát tiếng khi dùng nhiều tab |

</details>

---

<details open>
<summary><strong>🏷️ [TAG 02] Sơ đồ điểm ảnh &amp; Hệ tọa độ SVG Retina <code>2×</code> (<code>0.0px</code> sai lệch)</strong></summary>

<br/>

Toàn bộ cơ thể và các lớp biểu cảm của Kurisu không định vị rời rạc bằng pixel CSS mà dùng **chung một không gian vector SVG `viewBox="0 0 300 498"`** (`preserveAspectRatio="xMidYMax meet"`), cấp phát kết cấu ảnh **Retina `2×` WebP `q96` (`600×996`)**. Khi cửa sổ co giãn ở bất kỳ chiều rộng nào (`360px → 1440px`), mọi lớp mắt, má hồng và miệng co giãn theo **cùng một ma trận tỷ lệ đồng nhất**, cho sai số căn chỉnh `0.0px`.

```mermaid
flowchart TB
  VB["Khung tọa độ SVG thống nhất viewBox 0 0 300 498 (kết cấu 2x Retina WebP q96)"]
  VB --> BASE["Lớp nền fBaseImg (0,0 300x498 -> 600x996 px · 109.482 B)"]
  VB --> EYE["12 Lớp Mắt & Lông mày (80,112 140x66 -> 280x132 px · hoán đổi visibility)"]
  VB --> BLUSH["Lớp Má hồng màu nước fCheekBlush (88,168 124x40 -> 248x80 px · 7.088 B)"]
  VB --> MOUTH["8 Lớp Miệng tiết chế (126,204 48x32 -> 96x64 px · <= 17px SVG)"]
  EYE --> COS["Nội suy Cosine nâng y thuộc 56..62 cho bộ Chia tay (fEyeSadHalf / SadClosed / Farewell)"]
  MOUTH --> ST["4 nấc khẩu hình: 13x2 ngậm -> 14x4 hé -> 17x6 mở vừa -> 17x10 mở rõ"]
```

<br/>

<div align="center">
  <img src="docs/screenshots/mcp-face-rig-filmstrip.png" alt="Retina 2x Unified Face Rig Layer Alignment Filmstrip" width="100%" />
  <br/>
  <sub><em>Kiểm định căn chỉnh lớp mắt, má hồng và miệng ở tỷ lệ <code>2×</code> Retina cho cả dáng Đứng thẳng (<code>300×498</code>) và Khoanh tay làm việc (<code>600×1032</code>).</em></sub>
</div>

<br/>

| Thành phần lớp | Hệ tọa độ SVG | Kích thước điểm ảnh thực (`2×`) | Dung lượng WebP (`q96`) | Đặc tả kỹ thuật |
| :--- | :---: | :---: | :---: | :--- |
| **`fBaseImg` (Thân & Mắt mở)** | `(0, 0) · 300×498` | `600×996 px` | `109.482 B` | Tư thế chính diện chuẩn *Steins;Gate 0* |
| **9 lớp mắt biểu cảm chính** | `(80, 112) · 140×66` | `280×132 px` | `10.444 – 13.430 B` / lớp | `Half, Closed, Wink, Happy, Beam, Angry, Sad, Surprised, Shy` (`0px` lỗi lông mày kép) |
| **3 lớp mắt chia tay chuyển tiếp** | `(80, 112) · 140×66` | `280×132 px` | `10.464 – 11.604 B` / lớp | Ghép `fEyeSad` (vùng lông mày) + `Half/Closed/Beam` (mí mắt) qua đường nối cosine `y ∈ [56, 62]` |
| **`fCheekBlush` (Má hồng)** | `(88, 168) · 124×40` | `248×80 px` | `7.088 B` | Tự ẩn trong `Work Mode`; hiện dịu (`opacity: 0.90`) ở pha chia tay |
| **8 lớp miệng tiết chế** | `(126, 204) · 48×32` | `96×64 px` | `1.256 – 1.602 B` / lớp | Bề ngang khóa `<= 17px` (`13×2`, `14×4`, `17×6`, `17×10`) giữ trọn thần thái Huke |
| **Dáng khoanh tay (`Crossed`)** | CSS `%` trên `600×1032` | `600×1032 px` | WebP `q96` | Vùng mắt `(140, 224) 266×122`, vùng miệng `(258, 382) 82×50` |
| **Ảnh minh họa & Logo nguyên tác** | Toàn khung / `16:9` | `284×195 px` & `1000×563 px` | `22.576 B` & `105.472 B` | Logo Amadeus trong suốt + ảnh màn hình nứt **Memory Archive CG** |

</details>

---

<details open>
<summary><strong>🏷️ [TAG 03] Sơ đồ hoạt động tương tác &amp; Máy trạng thái hữu hạn (Interaction FSM)</strong></summary>

<br/>

Mọi tương tác người dùng (đăng nhập, xoa đầu, gõ phím tắt, Pomodoro, cuộc gọi tự động) và sự kiện Agent/Git (`PreInvocation`, `PostToolUse`, `Stop`) được điều phối theo một **Máy trạng thái hữu hạn (FSM)** khép kín chuẩn nguyên tác *Steins;Gate 0*.

```mermaid
stateDiagram-v2
  [*] --> LoginGate: "Mở bảng (User ID: Salieri)"
  LoginGate --> MemoryLoader: "Bấm Nghe đoạn mở đầu (05:12)"
  LoginGate --> AmadeusOnline: "Đăng nhập thành công (Enter / nút cam)"
  LoginGate --> DeletionFX: "Easter Egg: nhập Der Alte wurfelt nicht"

  state AmadeusOnline {
    [*] --> SeriousWorkMode
    SeriousWorkMode --> NormalMode: "Phím [W] / nút Work"
    NormalMode --> SeriousWorkMode: "Phím [W] / nút Work"
    SeriousWorkMode --> AutonomousCall: "Tác vụ >= 45s, >= 5 bước, >= 3 tệp hoặc Pomodoro 50m"
    NormalMode --> AutonomousCall: "Bấm nút Gọi [Auto-Call]"
    AutonomousCall --> SeriousWorkMode: "Enter (Nghe) / Esc (Từ chối)"
  }

  AmadeusOnline --> LoginGate: "Nút Khóa trong Log [L]"
  AmadeusOnline --> OverridePrompt: "Mở Purge trong Log [L]"
  OverridePrompt --> AmadeusOnline: "CANCEL / Esc"
  OverridePrompt --> DeletionFX: "Xác thực Der Alte wurfelt nicht"

  DeletionFX --> StandbyOffline: "Diễn 6 nhịp Huke + tắt CRT (8.0s)"
  StandbyOffline --> MemoryLoader: "Bấm KHOI TAO LAI HE THONG"
  MemoryLoader --> LoginGate: "Hoàn tất 4 giai đoạn (99.94%) / Bỏ qua"
```

<br/>

| Kênh tương tác | Cơ chế thực thi & Chống nhiễu | Hành vi phản hồi |
| :--- | :--- | :--- |
| **Chạm trực tiếp nhân vật** | Vùng chạm tách riêng trên `<svg>` (`hit-head`, `hit-eyes`, `hit-face`, `hit-tie`, `hit-coat`) | Xoa đầu (`headpat` / tăng chuỗi đỏ mặt), chạm mắt (`dont_stare`), chạm cà vạt (`christina_only` / `dkpepper`) |
| **Chớp mắt & Thở sinh học** | Bộ hẹn giờ ngẫu nhiên `3000 + random()*3000 ms` + xác suất nháy kép `16%`; nhịp thở CSS `4s` (`-1.6px`) | Tự dùng `fEyeSadHalf → fEyeSadClosed` khi đang buồn để tránh lóe mắt bình thường |
| **Agent Lifecycle Hooks** | Dedupe `PreInvocation` trong lượt `turnActive` (`< 600s`); triệt phát trùng `Stop` khi vừa nói | Bắt `git commit`, `git push` (đổi Worldline + `time_leap`), lỗi (`error`), dọn sạch (`error_resolved`), tích lũy `Lab Stats` |
| **Cầu nối MCP JSON-RPC (SEP-1865)** | Giao tiếp 2 chiều qua `postMessage`: `ui/message`, `ui/update-model-context`, `tools/call` | Đính kèm trạng thái Worldline/Pomodoro vào ngữ cảnh chat & điều khiển Kurisu trực tiếp bằng `/amadeus` |
| **Bảo vệ khi đã xóa lõi** | Lưu cờ `systemPurged: true` trên `amadeus_state.json`; vô hiệu `Hook` & khóa `amadeus_react` | Chỉ hiển thị logo + giới thiệu Viktor Chondria cho tới khi hoàn tất trình nạp `05:12` & đăng nhập lại |

</details>

---

## Yêu cầu hệ thống

| Hạng mục | Tối thiểu | Khuyến nghị |
| :--- | :--- | :--- |
| **Ứng dụng nền** | Google Antigravity Desktop | Phiên bản mới nhất |
| **Runtime** | Python `3.9+` *(zero-dependency, không cần Node.js hay `pip`)* | Python `3.10+` |
| **Hệ điều hành** | macOS `12+`, Linux, hoặc Windows `10/11` | macOS *(hỗ trợ thêm phát âm thanh Hook qua `afplay`)* |
| **RAM hệ thống** | `4 GB` *(plugin cần thêm ~`150 MB` RAM trống)* | `8 GB+` để chạy mượt Antigravity + bảng Amadeus |
| **Ổ cứng trống** | `15 MB` *(gói cài đặt runtime `12,16 MiB` gồm cả đoạn mở đầu `05:12`)* | `25 MB` |

### Mức tiêu thụ tài nguyên đo thực tế (`v7.0.0` · Retina `@2x`)

| Thành phần vận hành | Mức RAM đo thực tế | Ghi chú |
| :--- | :---: | :--- |
| **MCP Server** (`amadeus-mcp-server.py`) | `~15 MB` nghỉ · `~46 MB` hoạt động | Ổn định qua `100` chu kỳ poll (`+0,09 MB`), không rò rỉ bộ nhớ |
| **Giao diện MCP App** (WebView) | `+~92 MB` *(JS Heap `6,0 – 8,0 MB`)* | `22` lớp `2×` Retina WebP, bộ nhớ đệm **LRU khóa ở `10` clip**, tự giảm nhịp vẽ Canvas khi nhàn rỗi (`Eco Mode`) |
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

**Gỡ cài đặt sạch (macOS / Linux):**

```bash
chmod +x uninstall.sh && ./uninstall.sh
```

**Kích hoạt trong Antigravity:**
1. **Theme:** Vào **Settings → Appearance → Preset** → chọn **Amadeus Kurisu**.
2. **Bảng tương tác:** Nhấn **`+`** ở **Side Pane** bên phải (hoặc mở từ thanh **Sidebar** bên trái) → chọn **Amadeus Kurisu** *(làm mới MCP Servers một lần nếu vừa cài mới)*.
3. **Trò chuyện:** Gõ `/amadeus` trong khung chat để làm việc trực tiếp cùng Makise Kurisu.

---

## Phím tắt

| Phím | Thao tác | Phím | Thao tác |
| :---: | :--- | :---: | :--- |
| `Space` | Nghe lại / Dừng thoại (hoặc Tạm dừng trình nạp `05:12`) | `S` | Mở / đóng bảng **Voice Deck (44 thoại)** |
| `W` | Bật / tắt **Serious Work Mode** | `L` | Mở / đóng **Telemetry, Lab Stats, Khóa & Purge** |
| `P` | Bắt đầu / Tạm dừng **Pomodoro** | `M` | Bật / tắt giọng nói (`Voice`) |
| `E` | Mở / đóng **Biểu cảm & Bảng thử âm thanh** | `D` | Bật / tắt **DND** *(im lặng thông minh)* |
| `X` | Bật / tắt **Eco Mode** *(tiết kiệm pin Canvas)* | `←` / `→` | Tua lùi / tới `10s` khi phát đoạn mở đầu `05:12` |
| `Enter` / `Esc` | Đăng nhập / Nghe máy / Từ chối cuộc gọi / Đóng ngăn nổi | | |

---

## Cấu trúc dự án

```text
amadeus-kurisu-antigravity/
├── plugin.json                     # Manifest plugin Antigravity (v7.0.0)
├── mcp_config.json                 # Cấu hình MCP Server Python 3 (zero-dependency)
├── hooks.json                      # Cấu hình Lifecycle Hooks (Git-aware)
├── bin/amadeus-mcp-server.py       # MCP Server JSON-RPC 2.0 (stdio + flock Lease + Lab Stats + AutoCall + Purge)
├── hooks/amadeus-hook.py           # Bắt sự kiện Git/Build/Error-Recovery, Turn-Dedupe & AutoCall
├── skills/amadeus/SKILL.md         # Slash command /amadeus
├── themes/future-gadget-lab.json   # Theme Dark tương phản cao Amadeus Kurisu
├── assets/
│   ├── amadeus-app.html            # MCP App tự đóng gói (22 lớp Retina WebP + Login + Deletion + 4-Stage Loader)
│   ├── amadeus-logo-official.webp  # Logo Amadeus chính thức nền trong suốt (284×195)
│   ├── reinit-archive.webp         # Ảnh CG kho lưu trữ ký ức màn hình nứt (1000×563)
│   ├── amadeus-prologue.m4a        # Đoạn mở đầu Amadeus 05:12 (2,64 MB AAC-LC)
│   ├── voice-expressions.json      # Ánh xạ 6 biểu cảm & hệ tọa độ 300×498 cho 44 tệp âm thanh
│   ├── *.svg                       # Hình nền New chat, khung chat & biểu tượng Amadeus
│   └── voices/*.m4a                # 44 tệp giọng nói tiếng Nhật độc nhất
├── docs/screenshots/*.png          # Banner, ảnh minh họa giao diện Retina @2x & biểu đồ RMS/EMA
├── install.sh                      # Script cài đặt tự động cho macOS / Linux
├── install.ps1                     # Script cài đặt tự động cho Windows (PowerShell)
└── uninstall.sh                    # Script gỡ cài đặt sạch cho macOS / Linux
```

---

## Bản quyền

Mã nguồn phát hành theo giấy phép [MIT](LICENSE). Đây là dự án fan-made phi thương mại; nhân vật *Makise Kurisu*, biểu tượng *Amadeus* và nguyên tác *Steins;Gate / Steins;Gate 0* thuộc bản quyền của **MAGES. Inc., Chiyomaru Studio và Nitroplus**.
