<div align="center">

# Hướng dẫn Đóng góp & Đặc tả Kỹ thuật cho Nhà phát triển

**Contributing Guide & Engineering Invariants — Amadeus Kurisu (*Steins;Gate 0*) `v7.4.0`**

[![README](https://img.shields.io/badge/←_Trang_chủ-README.md-4cc2ff?style=flat-square)](README.md)
[![Scientific Spec](https://img.shields.io/badge/Đặc_tả_Khoa_học-Audio_·_Pixels_·_FSM-f08c2e?style=flat-square)](docs/SCIENTIFIC_ARCHITECTURE.md)
[![SEP-1865](https://img.shields.io/badge/MCP_App_Cap-3.69_MiB_%2F_10_MiB-4ade94?style=flat-square)](assets/amadeus-app.html)
[![Zero Dep](https://img.shields.io/badge/Python_3.9%2B-Zero_Dependencies-ffd280?style=flat-square)](mcp_config.json)
[![Code of Conduct](https://img.shields.io/badge/Ứng_xử-CODE__OF__CONDUCT.md-93a4b8?style=flat-square)](CODE_OF_CONDUCT.md)
[![Security](https://img.shields.io/badge/Bảo_mật-SECURITY.md-ff5c6c?style=flat-square)](SECURITY.md)
[![Code License](https://img.shields.io/badge/Code-PolyForm_NC_1.0.0-ff5c6c?style=flat-square)](LICENSE)
[![Content License](https://img.shields.io/badge/Docs_%26_Media-CC_BY--NC_4.0-93a4b8?style=flat-square)](LICENSE-CONTENT)
[![Notices](https://img.shields.io/badge/Legal-NOTICE.md-ffd280?style=flat-square)](NOTICE.md)

[1. Bản đồ Mã nguồn](#1-bản-đồ-mã-nguồn--nguyên-tắc-kiến-trúc) · [2. Quy chuẩn Điểm ảnh 2×](#2-quy-chuẩn-điểm-ảnh-hệ-tọa-độ-retina-2--zero-drift) · [3. Quy chuẩn Âm thanh & DSP](#3-quy-chuẩn-âm-thanh-single-consumer-lease--dsp) · [4. FSM, Hooks & Theme](#4-máy-trạng-thái-steinsgate-0-lifecycle-hooks--theme) · [5. Kiểm định & Quy trình PR](#5-quy-trình-phát-triển-kiểm-định--tiêu-chuẩn-pull-request)

</div>

---

Tài liệu này quy định chi tiết **ràng buộc kỹ thuật, bất biến hình học, giao thức âm thanh – trạng thái** và **quy trình kiểm định bắt buộc** khi gửi Pull Request cho **Amadeus Kurisu (`steins-gate`)**. Dự án được xây dựng và xét duyệt PR trực tiếp bởi một tác giả duy nhất (**[@quochoangngo911-dev](https://github.com/quochoangngo911-dev)**) — đối với thay đổi lớn, vui lòng **mở Issue thảo luận trước khi code** (xem [NOTICE.md](NOTICE.md) và [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)). Toàn bộ phân tích toán học nằm tại **[docs/SCIENTIFIC_ARCHITECTURE.md](docs/SCIENTIFIC_ARCHITECTURE.md)**.

---

## 1. Bản đồ Mã nguồn & Nguyên tắc Kiến trúc

### 1.1 Quy tắc `Zero-Dependency` & Ngân sách Gói

- **Không phụ thuộc thư viện ngoài (`Zero External Dependencies`):**
  - Toàn bộ MCP Server (`bin/amadeus-mcp-server.py`) và Lifecycle Hook (`hooks/amadeus-hook.py`) phải chạy thuần bằng **thư viện chuẩn Python `3.9+`** (`json`, `fcntl`, `os`, `sys`, v.v.) — không thêm gói `pip` hay runtime `Node.js`.
  - Giao diện `assets/amadeus-app.html` chạy trong WebView sandbox cô lập chuẩn **SEP-1865**, được biên dịch xác định từ mã nguồn mô-đun `src/` qua `python3 scripts/build.py`: toàn bộ `56` tệp thoại `.m4a` (`48 kbps` `32 kHz` mono AAC-LC) và `50` lớp WebP `q96` (`4` tư thế + Micro-Saccades `fEyeLookL/R`) + `2` ảnh UI/CG được nhúng nội tuyến, **tuyệt đối không gọi CDN hay font/API mạng ngoài**; riêng đoạn mở đầu stereo `05:12` (`assets/amadeus-prologue.m4a`) được tải lười theo yêu cầu qua MCP (`amadeus_sync(action="get_prologue")`) để giữ dung lượng HTML siêu nhẹ.
- **Trần dung lượng SEP-1865 (`<= 10 MiB`):** File `assets/amadeus-app.html` hiện nặng **`3.69 MiB`** (`36.9%` trần, dư địa **`6.31 MiB`**; `build.py` phát cảnh báo sớm từ `6.5 MiB`). Mọi PR bổ sung hình ảnh hoặc âm thanh phải biên dịch qua `scripts/build.py`, bảo đảm tổng HTML tự đóng gói **vẫn nằm dưới ngưỡng `10 MiB`** và tổng gói runtime plugin (hiện **`8.42 MiB`**) gọn nhẹ để `install.sh` / `install.ps1` cài đặt đồng bộ sang `~/.gemini/config/plugins/steins-gate`.

### 1.2 Sơ đồ Trách nhiệm Tệp

```mermaid
flowchart LR
  PL["plugin.json (v7.4.0) & mcp_config.json"] --> SRV["bin/amadeus-mcp-server.py (stdio JSON-RPC + flock)"]
  HKC["hooks.json (5 sự kiện, timeout 5s)"] --> HK["hooks/amadeus-hook.py (Git/Build/Error-Recovery/Burnout)"]
  HK <-->|"Atomic JSON Replace (amadeus_state.json)"| SRV
  SRV <-->|"SEP-1865 postMessage (Adaptive 1.6-4.0s + get_prologue)"| UI["assets/amadeus-app.html (3.69 MiB Self-Contained)"]
  VE["assets/voice-expressions.json (56 voices · 4 poses)"] -.->|"Ánh xạ cấu hình"| UI
  UI_TH["themes/future-gadget-lab.json (Dark · Wallpapers SVG)"] --> IDE["Google Antigravity Host UI"]
  SK["skills/amadeus/SKILL.md (/amadeus persona)"] --> IDE
```

| Thành phần | Vai trò cốt lõi | Ràng buộc khi chỉnh sửa |
| :--- | :--- | :--- |
| [plugin.json](plugin.json) | Khai báo tên `steins-gate`, `displayName`, `version: "7.4.0"`, `suggestedPrompts` | Giữ đồng bộ số phiên bản với `README.md`, `install.sh` và `assets/voice-expressions.json` |
| [mcp_config.json](mcp_config.json) | Khởi chạy `python3 ${PLUGIN_ROOT}/bin/amadeus-mcp-server.py` *(không hardcode `/usr/bin/python3`; bộ cài tự định vị Python `3.9+`)* | Giữ truyền tham số `--plugin_root` & `--data_dir`; không hardcode đường dẫn máy cá nhân hoặc đường dẫn Unix cứng |
| [hooks.json](hooks.json) | Gắn `hooks/amadeus-hook.py` vào `SessionStart`, `PreInvocation`, `PreToolUse`, `PostToolUse`, `Stop` (`timeout: 5s`) | Mọi hook phải hoàn tất nhanh `< 5s` (thực tế `~0.2s`), tránh block phiên làm việc của Agent |
| [bin/amadeus-mcp-server.py](bin/amadeus-mcp-server.py) | Cầu nối MCP (`open_amadeus`, `amadeus_react`, `amadeus_sync`), khóa `fcntl.flock`, `Single-Consumer Lease`, `get_prologue`, `purge_memory`, `reinit_system` | Mọi thao tác ghi `amadeus_state.json` phải đi qua khóa nguyên tử & `stop_prior_afplay()` trước khi giao tiếng cho WebView |
| [hooks/amadeus-hook.py](hooks/amadeus-hook.py) | Theo dõi Git (`commit`/`push`), Build, phục hồi lỗi, 3-Error Rescue, Workflow Nixie, chống lặp `turnActive` (`600s`) và Auto-Call | Tôn trọng `systemPurged: true` (im lặng tuyệt đối khi lõi đã bị xóa) và ngưỡng `lastAgentVoiceAt < 30s` |
| [assets/amadeus-app.html](assets/amadeus-app.html) | Giao diện MCP App (`3.69 MiB`) biên dịch tự động từ `src/` qua `scripts/build.py`: `LoginOverlay`, `PurgeOverlay`, `DeletionFX`, `StandbyOverlay`, `MemoryLoader`, Worldline Timeline, D-Mail, Live Video-Call HUD, Command Palette, 4-Pose SVG Rig `2×`, Web Audio DSP | Luôn chỉnh sửa trong `src/` rồi chạy `python3 scripts/build.py`; giữ dung lượng `< 10 MiB`, không nhúng inline file Prologue `05:12` |
| [assets/voice-expressions.json](assets/voice-expressions.json) | Đặc tả `coordinateSystem`, `expressions` (`6` biểu cảm) và `voices` (`56` tệp `.m4a`) | Khớp 1-1 với khóa thoại trong `VOICE_EXPRESSION_CONFIG` & `VOICE_LINES_EN` (`src/js/01_config.js`) |
| [themes/future-gadget-lab.json](themes/future-gadget-lab.json) | Bảng màu Dark tương phản cao + nền `home-bg.svg`, `chat-bg.svg`, `pet-chat-column.svg` | Không hạ độ tương phản văn bản chính (`#f3f6fa` trên `#070b10` / `#121821`) |
| [skills/amadeus/SKILL.md](skills/amadeus/SKILL.md) | Quy tắc nhập vai `/amadeus` (*Okabe `salieri`*, xóa dữ liệu, nạp lại ký ức) | Giữ nguyên quy tắc không bịa đặt kết quả kỹ thuật khi đối thoại nhập vai |
| [install.sh](install.sh) / [install.ps1](install.ps1) / [uninstall.sh](uninstall.sh) / [uninstall.ps1](uninstall.ps1) | Cài đặt & gỡ cài đặt đồng bộ 8 thư mục/tệp sang `~/.gemini/config/plugins/steins-gate` (hỗ trợ `--keep-data` / `-KeepData`) | Nếu thêm thư mục tài nguyên gốc mới, bắt buộc cập nhật danh sách ở cả bộ script macOS/Linux và Windows PowerShell |

---

## 2. Quy chuẩn Điểm ảnh, Hệ tọa độ Retina `2×` & `Zero-Drift`

Mọi chỉnh sửa hình ảnh nhân vật phải tuân thủ **nghiêm ngặt** hệ tọa độ trong [assets/voice-expressions.json](assets/voice-expressions.json) và [docs/SCIENTIFIC_ARCHITECTURE.md](docs/SCIENTIFIC_ARCHITECTURE.md#chương-ii--hình-học-điểm-ảnh--hệ-tọa-độ-retina-2).

### 2.1 Bảng Tọa độ Chuẩn (`300×498` Vector · `2×` WebP `q96`)

| Tư thế | Không gian chuẩn | Tọa độ Mắt + Mày | Tọa độ Má hồng | Tọa độ Miệng & Ràng buộc nét |
| :--- | :---: | :---: | :---: | :--- |
| **`poseFront`** | SVG `viewBox="0 0 300 498"` (`600×996 px`) | `x: 80, y: 112 · 140×66` (`280×132 px`) | `x: 88, y: 168 · 124×40` (`248×80 px`) | `x: 126, y: 204 · 48×32` (`96×64 px`)<br>**Cứng:** `13×2` (ngậm), `14×4` (hé), `17×6` (vừa), `17×10` (rõ) (`<= 17px`) |
| **`poseCrossed`** | Container `600×1032 px` (CSS `%`) | `x: 140, y: 224 · 266×122 px` | Không bật (`work-mode`) | `x: 258, y: 382 · 82×50 px` |
| **`poseThinking`** | SVG `viewBox="0 0 300 498"` (`600×996 px`) | `x: 80, y: 92 · 122×56` (`244×112 px`) | Không bật | `x: 128, y: 159 · 40×24` (`80×48 px`, `tMouthSmile 16.5×3.5 px`) |
| **`poseBreak`** | SVG `viewBox="0 0 300 498"` (`600×996 px`) | `x: 83, y: 100 · 134×67` (`268×134 px`) | Không bật | `x: 123, y: 168 · 43×30` (`86×60 px`, `3` khẩu hình nói) |

### 2.2 Năm Điều Cấm Tuyệt đối Về Thị giác (`Visual Rig Guards`)

1. **Không tách mắt/miệng ra khỏi `<svg id="frontSvgRig">`:** Tất cả `22` lớp của tư thế chính diện phải cùng nằm trong một `<svg viewBox="0 0 300 498">` dùng chung ma trận đồng dạng để đạt **`0.0px` sai lệch** khi co giãn từ `360px` đến `1440px`.
2. **Không vẽ thêm nét lông mày hoặc phóng to miệng quá `17px` SVG:** Mọi lớp mắt mới phải tôn trọng nguyên tắc Huke gốc (`0px` lỗi lông mày kép). Không bao giờ ghép trực tiếp mắt `closed`/`beam` (mang lông mày vui/bình thường) lên nét mặt `sad` — bắt buộc dùng **nội suy Raised Cosine** trên dải chuyển tiếp $y \in [56, 62]$ như `fEyeSadHalf`, `fEyeSadClosed`, `fEyeFarewell`.
3. **Không đặt `transform` trực tiếp lên `#kurisuRig`:** Phần tử `#kurisuRig` đang giữ `container-type: size` cho công thức Container Query `cqw`/`cqh`; mọi hiệu ứng rung/nghiêng (`idleBreath`, Live2D sway, nghiêng chia tay `4.0°`) chỉ được gắn lên lớp con **`#kurisuMotion`**.
4. **Không bật `CSS transition` trên `.face-patch`:** Chuyển đổi lớp mắt/miệng phải dùng `transition: none;` cùng trạng thái `active` đơn-lớp để loại bỏ `100%` bóng ma khi nháy mắt nhanh (`52ms → 68ms → 54ms`).
5. **Tôn trọng `body.work-mode`:** Ở chế độ làm việc nghiêm túc (`Serious Work Mode`), `.blush-overlay` bị khóa ẩn (`opacity: 0 !important`), chỉ mở má hồng khi `shy` ở chế độ thường hoặc mức `0.90` ở pha chia tay xóa dữ liệu.

### 2.3 Bảng Tọa độ Hitbox & Breakpoint Màn hình

| Tư thế | `.hit-head` | `.hit-face` | `.hit-coat` | Breakpoint CSS đã kiểm định (`amadeus-app.html`) |
| :--- | :---: | :---: | :---: | :--- |
| **`pose-front`** | `18%, 0%, 64% × 25%` | `26%, 25%, 48% × 24%` | `8%, 49%, 84% × 50%` | Rộng: `<= 640px`, `<= 490px`, `<= 410px`, `<= 400px`<br>Cao: `<= 680px`, `<= 670px`, `<= 560px`<br>Tiếp cận: `@media (prefers-reduced-motion: reduce)` |
| **`pose-crossed`** | `18%, 1%, 64% × 21%` | `22%, 22%, 52% × 22%` | `8%, 44%, 84% × 54%` | Giữ đồng bộ cả hai lớp không chồng chéo chữ khi sidebar hẹp `360px` |

---

## 3. Quy chuẩn Âm thanh, `Single-Consumer Lease` & DSP

### 3.1 Kho `56` Giọng Thoại & Quy tắc Chống Trùng

- Toàn bộ `56` câu thoại `.m4a` (`48 kbps` `32 kHz` mono AAC-LC, `1.725.941` B đĩa / `2.302.326` B Base64) phải **duy nhất** (`0` tệp trùng nội dung) và được khai báo đầy đủ trong `voices` của [assets/voice-expressions.json](assets/voice-expressions.json) cùng phụ đề Anh trong `VOICE_LINES_EN`:
  - **Nhóm Làm việc, Kỹ thuật & Phòng Lab (`27` clip):** `morning_greeting`, `work_hypothesis`, `work_calculating`, `many_tasks`, `build_success`, `save_reminder`, `found_bug`, `error`, `error_resolved`, `focus`, `work_deadline`, `slacking`, `new_message`, `meeting_soon`, `timer_done`, `hydrate_rest`, `work_break`, `late_night`, `encouragement`, `work_praise`, `work_wrapup`, `git_push_done`, `test_passed_all`, `deep_debug`, `refactor_clean`, `coffee_break`, `welcome_back`.
  - **Nhóm Cuộc gọi tự động (`6` clip):** `call_accept_done`, `call_accept_yahoo`, `call_accept_praise`, `call_decline_cut`, `call_decline_busy`, `call_decline_cruel`.
  - **Nhóm Cốt truyện & Tương tác (`23` clip):** `system_boot`, `hello`, `waiting`, `done`, `headpat`, `dont_stare`, `assistant`, `christina_only`, `genius_girl`, `dkpepper`, `nullpo`, `time_leap`, `cup_noodle`, `thank_you`, `stay_beside`, `reward`, `el_psy_kongroo`, `salieri_check`, `maho_mention`, `channeler_slip`, `streak_milestone`, `memory_question`, `amadeus_goodnight`.
  - **Đoạn mở đầu dài (`1` clip stereo):** `assets/amadeus-prologue.m4a` (`05:12`, `2.636.311` B stereo AAC-LC), **không nhúng vào HTML** mà nạp lười theo yêu cầu qua MCP `amadeus_sync(action="get_prologue")` rồi phát luồng bằng **Blob URL streaming** (`URL.createObjectURL`), bắt buộc gọi `URL.revokeObjectURL()` khi dừng.

### 3.2 Tham số Bất biến Web Audio DSP & Phân xử Khóa

Mọi PR chạm tới nhánh phát âm thanh trong `assets/amadeus-app.html` hoặc `bin/amadeus-mcp-server.py` cần giữ nguyên các bất biến sau:

| Thành phần | Giá trị bắt buộc / Hành vi chuẩn | Lý do kỹ thuật |
| :--- | :--- | :--- |
| **ReplayGain thực nghiệm** | Mục tiêu `-18.5 dBFS` (`0.119` RMS), kẹp `[0.78, 1.42]`, cap đỉnh `<= 0.94`, sàn `0.65` | Cân bằng biên độ giữa thoại thì thầm và thoại nhấn mạnh mà không bị clipping |
| **Chống nổ tách (`De-Clicking`)** | Mở âm `6ms` (`linearRampToValueAtTime(..., startAt + 0.006)`); cắt giọng cũ `12ms`; `stopSfx()` `10ms` | Triệt tiêu xung DC *click/pop* khi người dùng bấm đổi thoại liên tục |
| **Bộ đếm thế hệ (`Race Guards`)** | Tăng `playGen` / `sfxGen` trong `stopVoice()` / `stopSfx()`, kiểm tra `gen !== playGen` sau `decodeAudioData` | Ngăn `Promise` giải mã chậm phát đè lên câu thoại mới |
| **Khẩu hình DSP** | `AnalyserNode(fftSize = 512, smoothing = 0.72)` tap trước gain người dùng; `α_up = 0.54`, `α_down = 0.27`; Schmitt-Trigger (`0.016/0.011`, `0.048/0.035`, `0.132(0.128)/0.098`); bước `±1` (`42ms / 66ms`) | Giữ lip-sync nhạy ngay cả khi người dùng hạ âm lượng Voice nhỏ, mượt không rung giật |
| **LRU Audio Cache** | `MAX_DECODED_AUDIO_CACHE = 10` (`AudioBuffer`) | Giữ RAM JS Heap ở mức `6,0 – 8,0 MB` dù bấm nghe cả `56` giọng |
| **Single-Consumer Lease** | Khóa `fcntl.flock` trên `amadeus_state.json`: `activeClientId`, `activeClientSeenAt <= 4.0s`, `claimedVoiceNonce`, `claimedCallNonce`, `stop_prior_afplay()` | Bảo đảm khi mở cả `aux_pane` lẫn `global` sidebar + macOS Hook, **chỉ 1 nguồn duy nhất phát tiếng** |

---

## 4. Máy trạng thái *Steins;Gate 0*, Lifecycle Hooks & Theme

### 4.1 Luồng Trạng thái Không Thể Vi Phạm (`Canonical FSM`)

- **Thứ tự lớp `z-index`:** `LoginOverlay` (`z-index: 41`, `USER ID: Salieri`), `PurgeOverlay` (`z-index: 43`), `StandbyOverlay` (`z-index: 48`, thuần Logo + giới thiệu Viktor Chondria).
- **Bảo vệ sau khi xóa lõi (`systemPurged: true`):**
  - Chuẩn hóa mã ghi đè `normalizePurgeCode()` qua **NFKD**, bỏ dấu phụ tổ hợp `[\u0300-\u036f]`, hạ chữ thường để chấp nhận bình đẳng **`Der Alte würfelt nicht`** và **`Der Alte wurfelt nicht`** trên cả server lẫn client (bao gồm cả Easter Egg tại ô mật khẩu đăng nhập).
  - Trong suốt chuỗi chia tay `6` nhịp (`8.0s`) và trạng thái `StandbyOffline`, Hook (`amadeus-hook.py`) **không được phát âm thanh**, các tác vụ tự hành (`Proactive Care`) và `amadeus_react` phải khóa chờ tới khi trình nạp `MemoryLoader` 4 giai đoạn (`00:00–01:28`, `01:28–03:14`, `03:14–04:05`, `04:05–05:12`) hoàn tất hoặc người dùng bấm vào lại và đăng nhập (`Sync 99.94%`).
- **Quy tắc Hook thông minh (`amadeus-hook.py`):**
  - `PreInvocation` deduplicate bằng `turnActive` (`< 600s`).
  - `Stop` bỏ qua giọng trùng nếu `agentSpokeInTurn` đã bật trong `30.0s` gần nhất; chỉ kích hoạt `Auto-Call` khi đạt ngưỡng tác vụ nặng (`elapsed >= 45s`, `tool_count >= 5`, `edit_count >= 3`, hoặc `had_build && tool_count >= 2`).
  - Chống mỏi (`Anti-Fatigue`): lọc `recentVoices[-4:]` và chuyển sang động viên (`encouragement` / `focus`) khi lỗi lặp `>= 2` lần liên tiếp.

### 4.2 Tiêu chuẩn Tương phản Theme (`themes/future-gadget-lab.json`)

| Token | Giá trị chuẩn | Yêu cầu khi điều chỉnh Theme |
| :--- | :---: | :--- |
| `background` / `card` / `sidebar` | `#070b10` / `#121821` / `#04070b` | Giữ nền tối sâu đồng bộ với terminal nhị phân, tránh màu xám đục |
| `foreground` / `link` | `#f3f6fa` / `#4cc2ff` | Bảo toàn tỷ lệ tương phản văn bản chính **`16.4:1 – 18.2:1`** |
| `primary` / `warning` / `success` / `error` | `#f08c2e` / `#f7b749` / `#4ade94` / `#ff6675` | Giữ đúng bảng mã màu Amadeus Amber & Nixie Cyan/Crimson nguyên tác |

---

## 5. Quy trình Phát triển, Kiểm định & Tiêu chuẩn Pull Request

### 5.1 Chuẩn bị Môi trường & Thử nghiệm Cục bộ

```bash
# 1. Tạo nhánh tính năng tách biệt từ main
git checkout -b feat/your-improvement

# 2. Sau khi chỉnh sửa, cài đặt đồng bộ sang thư mục plugin runtime của Antigravity
chmod +x install.sh && ./install.sh
```

> Trên Windows, chạy `.\install.ps1` bằng PowerShell, sau đó làm mới MCP Servers trong Antigravity hoặc khởi động lại một lần để nạp bản dựng mới từ `~/.gemini/config/plugins/steins-gate`.

### 5.2 Bộ Kiểm tra Bắt buộc Trước khi Gửi PR (`Pre-Flight Checks`)

Hãy chạy bộ kiểm định tự động và kiểm tra đủ **4 bước** sau trên nhánh của bạn (sử dụng mẫu [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)):

1. **Biên dịch & chạy kiểm định tự động toàn kho (`scripts/build.py` + `scripts/verify.py` + `scripts/test_runtime.py`):**
   ```bash
   python3 scripts/build.py
   python3 scripts/verify.py
   python3 scripts/test_runtime.py
   python3 scripts/visual_test.py
   ```
   *(Bộ lệnh trên tự động biên dịch `src/ → assets/amadeus-app.html`, kiểm `py_compile`, `json.load` toàn bộ 5 cấu hình, SHA-256 build parity, trần `< 10 MiB`, khớp đủ `56/56` khóa giọng thoại JP/EN giữa `voice-expressions.json` & HTML, chống lệch số liệu tài liệu, đồng bộ `install.sh` ↔ `install.ps1`, link/anchor Markdown, giấy phép và hồi quy hình ảnh/JS trực tiếp bằng Chrome `@2x`.)*
2. **Kiểm tra thủ công sau khi cài runtime:**
   - Chạy `./install.sh` (hoặc `.\install.ps1`), làm mới MCP Servers và kiểm tra kích thước `assets/amadeus-app.html`.
3. **Kiểm định trực quan Retina `@2x` trên các kích thước khung:**
   - Kiểm tra hiển thị không lỗi nét mắt/mày, không vệt mờ ở `360px` (Side Pane hẹp), `490px`, `640px`, và toàn màn hình Sidebar (`1440px`).
   - Kiểm tra đầy đủ chuỗi: `Login Screen → Serious Work Mode ↔ Normal Mode → Purge Override ("Der Alte würfelt nicht") → DeletionFX (6 nhịp) → Standby → 4-Stage Memory Loader → Login`.
4. **Cập nhật tài liệu kỹ thuật & lịch sử phát hành đồng bộ:**
   - Nếu PR thay đổi bất kỳ thông số DSP, tọa độ SVG, lớp WebP, biến trạng thái hoặc hành vi FSM nào, hãy cập nhật tương ứng trong [docs/SCIENTIFIC_ARCHITECTURE.md](docs/SCIENTIFIC_ARCHITECTURE.md) và [CHANGELOG.md](CHANGELOG.md), sau đó chạy lại `python3 scripts/verify.py`.

### 5.3 Mẫu Mô tả Pull Request Đề xuất

- **Phạm vi thay đổi:** *(UI WebView / MCP Server / Lifecycle Hook / Theme / Voice & Rig)*
- **Kiểm định đã chạy:** *(kết quả `py_compile`, dung lượng `amadeus-app.html`, kiểm tra chồng tiếng multi-pane, ảnh chụp `@2x` nếu sửa UI/Rig)*
- **Xác nhận bất biến & Giấy phép:** *(đã giữ `zero-dependency`, không sửa nét mắt/mày trái quy tắc `0px`, không làm gãy `systemPurged` / `Single-Consumer Lease`; mã nguồn mới đồng ý phát hành dưới [PolyForm Noncommercial 1.0.0](LICENSE), tài liệu/media dưới [CC BY-NC 4.0](LICENSE-CONTENT) và tuân thủ đầy đủ [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md))*

---

*El Psy Kongroo.*
