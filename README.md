<div align="center">

<img src="docs/screenshots/theme-home-screen.png" alt="Amadeus Kurisu — Steins;Gate 0 Theme Banner" width="100%" />

# Amadeus Kurisu — Steins;Gate 0

**High-Contrast UI Theme & Lifelike SEP-1865 MCP Companion App for Google Antigravity**

[![Version](https://img.shields.io/badge/version-v7.0.0-f08c2e?style=flat-square)](plugin.json)
[![Platform](https://img.shields.io/badge/Google_Antigravity-Plugin_%26_MCP_App-4cc2ff?style=flat-square)](mcp_config.json)
[![Runtime](https://img.shields.io/badge/Python_3.9%2B-Zero_Dependencies-4ade94?style=flat-square)](bin/amadeus-mcp-server.py)
[![Voices](https://img.shields.io/badge/JP_Voices-44_Unique_Clips-ffd280?style=flat-square)](assets/voice-expressions.json)
[![License](https://img.shields.io/badge/license-MIT-93a4b8?style=flat-square)](LICENSE)

[Tính năng](#tính-năng-chính) · [Giao diện](#giao-diện-thực-tế) · [Yêu cầu hệ thống](#yêu-cầu-hệ-thống) · [Cài đặt](#cài-đặt-nhanh) · [Phím tắt](#phím-tắt) · [Cấu trúc](#cấu-trúc-dự-án)

</div>

---

## Tính năng chính

| Thành phần | Mô tả ngắn gọn |
| :--- | :--- |
| **Khung mặt Retina `2×` WebP** | 22 lớp `600×996` **WebP `q96`** nhẹ hơn `82%` PNG trên hệ tọa độ `300×498` (`0.0px` lệch, qua 12 vòng kiểm định mắt: `0px` lỗi lông mày kép & `0px` chấm mờ nháy mắt, gồm cả 3 lớp nhắm mắt/mỉm cười giữ nguyên lông mày buồn tự nhiên), **6 biểu cảm Huke chân thực**, chớp mắt `3–6s`, thở `4s` và **Live2D vi mô** gật/nghiêng đầu theo giọng nói. |
| **Khẩu hình 4 nấc & LRU RAM** | Động học môi tuần tự (`ngậm → hé → mở vừa → mở rõ`, giữ bề ngang `<= 17px` chuẩn sprite gốc) bằng **Web Audio API**, tự khép miệng khi dừng và tích hợp **bộ nhớ đệm LRU tối đa `10` clip** tránh phình RAM. |
| **44 giọng Nhật độc nhất** | 0 trùng lặp (kiểm định tương quan `44×44`), ánh xạ cảm xúc tại `assets/voice-expressions.json`, kèm **Voice Deck 4 tab** (*Tất cả / Làm việc / Cuộc gọi / Giao tiếp*) và **Bảng thử âm thanh** trực tiếp. |
| **Hook Git thông minh & Auto-Call** | Tự động bắt `git commit`, `git push` *(đổi đường thế giới & phát `time_leap`)*, xử lý sạch lỗi (`error_resolved`), khóa cấp quyền phát đơn-khách (`Single-Consumer Lease`) chống chồng giọng khi mở nhiều khung, chống lặp `PreInvocation`, và tự đổ chuông gọi báo hoàn tất sau tác vụ nặng (`>= 45s`, `>= 5 bước`, `>= 3 tệp`). |
| **Đăng nhập, Nhật ký & `Purge`** | **Màn hình đăng nhập chuẩn *Steins;Gate 0*** tích hợp **hồ sơ Dự án Amadeus & Dữ liệu ký ức** (`28/07/2010`, giải mã vùng hải mã thành `0` và `1`, nút nghe trực tiếp đoạn mở đầu `05:12`); **Serious Work Mode** khoanh tay + **Pomodoro `25m / 50m / 5m`**, **Lab Stats & Streak**, xuất nhật ký (`salieri`), mã xóa **`Der Alte würfelt nicht`** với **biểu cảm mỉm cười chia tay tự nhiên trên nhân vật Kurisu HD gốc + trình nạp dữ liệu ký ức 4 giai đoạn không chồng lấn** (`01 Hộp 0 & 1 → 02 Vùng hải mã → 03 Tái lập lõi → 04 Amadeus`) chuyển mượt về màn hình đăng nhập. |
| **UI Theme, `/amadeus` & Đa nền tảng** | Theme Dark ma trận nhị phân độ tương phản cao (`16.4:1 – 18.2:1`), đồng hồ ống Nixie `1.048596`, skill `/amadeus`, kèm bộ cài & gỡ tự động cho **macOS/Linux** (`install.sh`, `uninstall.sh`) và **Windows** (`install.ps1`). |

---

## Giao diện thực tế

<div align="center">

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

## Yêu cầu hệ thống

| Hạng mục | Tối thiểu | Khuyến nghị |
| :--- | :--- | :--- |
| **Ứng dụng nền** | Google Antigravity Desktop | Phiên bản mới nhất |
| **Runtime** | Python `3.9+` *(zero-dependency, không cần Node.js hay `pip`)* | Python `3.10+` |
| **Hệ điều hành** | macOS `12+`, Linux, hoặc Windows `10/11` | macOS *(hỗ trợ thêm phát âm thanh Hook qua `afplay`)* |
| **RAM hệ thống** | `4 GB` *(plugin cần thêm ~`150 MB` RAM trống)* | `8 GB+` để chạy mượt Antigravity + bảng Amadeus |
| **Ổ cứng trống** | `15 MB` *(gói cài đặt thực tế ~`11,5 MB` gồm cả đoạn mở đầu 5:12)* | `25 MB` |

### Mức tiêu thụ tài nguyên đo thực tế (`v7.0.0` · Retina `@2x`)

| Thành phần vận hành | Mức RAM đo thực tế | Ghi chú |
| :--- | :---: | :--- |
| **MCP Server** (`amadeus-mcp-server.py`) | `~15 MB` nghỉ · `~46 MB` hoạt động | Ổn định qua 100 chu kỳ poll (`+0,09 MB`), không rò rỉ bộ nhớ |
| **Giao diện MCP App** (WebView) | `+~92 MB` *(JS Heap `6,0 – 8,0 MB`)* | 19 lớp `2×` Retina WebP (-82,6% PNG), bộ đệm âm thanh **LRU khóa ở `10` clip**, tự giảm nhịp vẽ Canvas khi nhàn rỗi (`Eco Mode`) |
| **Lifecycle Hooks** (`amadeus-hook.py`) | `0 MB` nền *(bật ~`16 MB` trong ~`0,2s`)* | Chỉ chạy thoáng qua theo sự kiện agent/Git rồi tự giải phóng |
| **Tổng mức tiêu thụ thêm** | **`~15 MB`** *(ẩn)* · **`~140 MB`** *(đang mở)* | Nhẹ hơn một tab trình duyệt thông thường; phát đoạn mở đầu 5:12 bằng **Blob URL streaming** không giữ PCM trong RAM |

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
| `Space` | Nghe lại / Dừng câu thoại hiện tại | `S` | Mở / đóng bảng **Voice Deck (44 thoại)** |
| `W` | Bật / tắt **Serious Work Mode** | `L` | Mở / đóng **Telemetry, Lab Stats & SFX** |
| `P` | Bắt đầu / Tạm dừng **Pomodoro** | `M` | Bật / tắt giọng nói (`Voice`) |
| `E` | Mở / đóng **Biểu cảm & Bảng thử âm thanh** | `D` | Bật / tắt **DND** *(im lặng thông minh)* |
| `X` | Bật / tắt **Eco Mode** *(tiết kiệm pin Canvas)* | `Enter` / `Esc` | **Nghe máy** / **Từ chối** cuộc gọi (hoặc đóng ngăn nổi) |

---

## Cấu trúc dự án

```text
amadeus-kurisu-antigravity/
├── plugin.json                  # Manifest plugin Antigravity (v7.0.0)
├── mcp_config.json              # Cấu hình MCP Server Python 3 (zero-dependency)
├── hooks.json                   # Cấu hình Lifecycle Hooks (Git-aware)
├── bin/amadeus-mcp-server.py    # MCP Server JSON-RPC 2.0 (stdio + flock + Lab Stats + AutoCall)
├── hooks/amadeus-hook.py        # Bắt sự kiện Git/Build/Error-Recovery & kích hoạt gọi tự động
├── skills/amadeus/SKILL.md      # Slash command /amadeus
├── themes/future-gadget-lab.json# Theme Dark tương phản cao Amadeus Kurisu
├── assets/
│   ├── amadeus-app.html         # MCP App tự đóng gói (2× Retina WebP Rig + Live2D vi mô + LRU Audio)
│   ├── voice-expressions.json   # Cấu hình ánh xạ 6 biểu cảm cho 44 tệp âm thanh
│   ├── *.svg                    # Hình nền New chat, khung chat & biểu tượng Amadeus
│   └── voices/*.m4a             # 44 tệp giọng nói tiếng Nhật độc nhất
├── docs/screenshots/*.png       # Ảnh banner & minh họa giao diện Retina @2x
├── install.sh                   # Script cài đặt tự động cho macOS / Linux
├── install.ps1                  # Script cài đặt tự động cho Windows (PowerShell)
└── uninstall.sh                 # Script gỡ cài đặt sạch cho macOS / Linux
```

---

## Bản quyền

Mã nguồn phát hành theo giấy phép [MIT](LICENSE). Đây là dự án fan-made phi thương mại; nhân vật *Makise Kurisu*, biểu tượng *Amadeus* và nguyên tác *Steins;Gate / Steins;Gate 0* thuộc bản quyền của **MAGES. Inc., Chiyomaru Studio và Nitroplus**.

> Phiên bản tùy biến/Việt hóa dựa trên dự án gốc [amadeus-kurisu-antigravity](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity) của `quochoangngo911-dev` (MIT License).
