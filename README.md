<div align="center">

<img src="docs/screenshots/theme-home-screen.png" alt="Amadeus Kurisu — Steins;Gate 0 Theme Banner" width="100%" />

# Amadeus Kurisu — Steins;Gate 0

**High-Contrast UI Theme & Lifelike SEP-1865 MCP Companion App for Google Antigravity**

[![Version](https://img.shields.io/badge/version-v6.2.0-f08c2e?style=flat-square)](plugin.json)
[![Platform](https://img.shields.io/badge/Google_Antigravity-Plugin_%26_MCP_App-4cc2ff?style=flat-square)](mcp_config.json)
[![Runtime](https://img.shields.io/badge/Python_3.9%2B-Zero_Dependencies-4ade94?style=flat-square)](bin/amadeus-mcp-server.py)
[![Voices](https://img.shields.io/badge/JP_Voices-38_Unique_Clips-ffd280?style=flat-square)](assets/voice-expressions.json)
[![License](https://img.shields.io/badge/license-MIT-93a4b8?style=flat-square)](LICENSE)

[Tính năng](#tính-năng-chính) · [Giao diện](#giao-diện-thực-tế) · [Yêu cầu hệ thống](#yêu-cầu-hệ-thống) · [Cài đặt](#cài-đặt-nhanh) · [Phím tắt](#phím-tắt) · [Cấu trúc](#cấu-trúc-dự-án)

</div>

---

## Tính năng chính

| Thành phần | Mô tả ngắn gọn |
| :--- | :--- |
| **Khung mặt SVG `300×498`** | 18 lớp PNG lossless đồng bộ hệ tọa độ (`0.0px` lệch), **6 biểu cảm chân thực chuẩn nét Huke** (*Bình thường, Vui, Giận, Buồn, Ngạc nhiên, Ngượng*), chớp mắt tự nhiên mỗi `3–6s` và nhịp thở `4s`. |
| **Khẩu hình 4 nấc tiết chế** | Động học môi chuyển tuần tự (`ngậm → hé → mở vừa → mở rõ`, giữ giới hạn bề ngang `17px` như sprite gốc) điều khiển bằng **Web Audio API tiền khuếch đại**, tự khép miệng khi dừng hoặc hết tiếng. |
| **38 giọng Nhật độc nhất** | 0 trùng lặp, ánh xạ cảm xúc tại `assets/voice-expressions.json`, kèm **Voice Deck 4 tab** (*Tất cả / Làm việc / Cuộc gọi / Giao tiếp*) và **Bảng thử âm thanh** trực tiếp. |
| **Cuộc gọi tự động (Auto-Call)** | Tự động đổ chuông gọi báo hoàn tất khi xong tác vụ nặng (`>= 45s`, `>= 5 bước`, `>= 3 tệp`, Build nhiều bước) hoặc hết phiên Deep Focus `50m` với 6 câu thoại Nghe máy / Từ chối. |
| **Serious Work Mode** | Chế độ nghiên cứu khoanh tay nghiêm túc (không đỏ mặt), đồng hồ tập trung **Pomodoro `25m / 50m / 5m`** kèm thanh tiến độ và nhắc nghỉ ngơi, lưu file theo thời gian thực. |
| **UI Theme & `/amadeus`** | Theme Dark ma trận nhị phân độ tương phản cao (`16.4:1 – 18.2:1`), đồng hồ ống Nixie `1.048596`, màn hình *New chat* sống động, Lifecycle Hooks và skill nhập vai `/amadeus`. |

---

## Giao diện thực tế

<div align="center">

### 6 biểu cảm chân thực & khẩu hình tiết chế (`300×498` SVG Rig)

<img src="docs/screenshots/mcp-expressions-6.png" alt="6 Realistic Expressions and Restrained Lip-Sync" width="100%" />

<br/><br/>

### Tương tác trên Side Pane & Toàn khung Sidebar

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Serious Work Mode &amp; Pomodoro</strong><br/><br/>
      <img src="docs/screenshots/mcp-work-mode.png" alt="Serious Work Mode" width="100%" />
    </td>
    <td align="center" width="50%">
      <strong>Biểu cảm &amp; Bảng thử âm thanh</strong><br/><br/>
      <img src="docs/screenshots/mcp-expressions.png" alt="Expressions and Audio Test Panel" width="100%" />
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>Voice Deck (38 câu thoại Nhật)</strong><br/><br/>
      <img src="docs/screenshots/mcp-soundboard.png" alt="38-Clip Voice Deck" width="100%" />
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
| **Ổ cứng trống** | `10 MB` *(gói cài đặt thực tế chỉ `5,26 MB`)* | `20 MB` |

### Mức tiêu thụ tài nguyên đo thực tế (`v6.2.0` · Retina `@2x`)

| Thành phần vận hành | Mức RAM đo thực tế | Ghi chú |
| :--- | :---: | :--- |
| **MCP Server** (`amadeus-mcp-server.py`) | `~15 MB` nghỉ · `~46 MB` hoạt động | Ổn định qua 100 chu kỳ poll (`+0,09 MB`), không rò rỉ bộ nhớ |
| **Giao diện MCP App** (WebView) | `+~92 MB` *(JS Heap `5,4 – 6,8 MB`)* | Gồm 18 lớp SVG HD, nền ma trận `160ms` & giải mã Web Audio |
| **Lifecycle Hooks** (`amadeus-hook.py`) | `0 MB` nền *(bật ~`16 MB` trong ~`0,2s`)* | Chỉ chạy thoáng qua theo sự kiện agent rồi tự giải phóng |
| **Tổng mức tiêu thụ thêm** | **`~15 MB`** *(ẩn)* · **`~140 MB`** *(đang mở)* | Nhẹ hơn một tab trình duyệt thông thường; **dung lượng đĩa `5,26 MB`** |

---

## Cài đặt nhanh

```bash
git clone https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity.git
cd amadeus-kurisu-antigravity
chmod +x install.sh && ./install.sh
```

> **Windows:** Sao chép thư mục dự án vào `%USERPROFILE%\.gemini\config\plugins\steins-gate\` và đổi `/usr/bin/python3` thành `python` trong `mcp_config.json` cùng `hooks.json`.

**Kích hoạt trong Antigravity:**
1. **Theme:** Vào **Settings → Appearance → Preset** → chọn **Amadeus Kurisu**.
2. **Bảng tương tác:** Nhấn **`+`** ở **Side Pane** bên phải (hoặc mở từ thanh **Sidebar** bên trái) → chọn **Amadeus Kurisu** *(làm mới MCP Servers một lần nếu vừa cài mới)*.
3. **Trò chuyện:** Gõ `/amadeus` trong khung chat để làm việc trực tiếp cùng Makise Kurisu.

---

## Phím tắt

| Phím | Thao tác | Phím | Thao tác |
| :---: | :--- | :---: | :--- |
| `Space` | Nghe lại / Dừng câu thoại hiện tại | `S` | Mở / đóng bảng **Voice Deck (38 thoại)** |
| `W` | Bật / tắt **Serious Work Mode** | `L` | Mở / đóng **Telemetry Log & AutoCall** |
| `P` | Bắt đầu / Tạm dừng **Pomodoro** | `M` | Bật / tắt giọng nói (`Voice`) |
| `E` | Mở / đóng **Biểu cảm & Bảng thử âm thanh** | `Enter` / `Esc` | **Nghe máy** / **Từ chối** cuộc gọi (hoặc đóng ngăn nổi) |

---

## Cấu trúc dự án

```text
amadeus-kurisu-antigravity/
├── plugin.json                  # Manifest plugin Antigravity (v6.2.0)
├── mcp_config.json              # Cấu hình MCP Server Python 3 (zero-dependency)
├── hooks.json                   # Cấu hình Lifecycle Hooks
├── bin/amadeus-mcp-server.py    # MCP Server JSON-RPC 2.0 (stdio + flock + AutoCall)
├── hooks/amadeus-hook.py        # Đồng bộ trạng thái phiên & kích hoạt gọi tự động
├── skills/amadeus/SKILL.md      # Slash command /amadeus
├── themes/future-gadget-lab.json# Theme Dark tương phản cao Amadeus Kurisu
├── assets/
│   ├── amadeus-app.html         # MCP App tự đóng gói (SVG Rig 300×498 + Web Audio lip-sync)
│   ├── voice-expressions.json   # Cấu hình ánh xạ 6 biểu cảm cho 38 tệp âm thanh
│   ├── *.svg                    # Hình nền New chat, khung chat & biểu tượng Amadeus
│   └── voices/*.m4a             # 38 tệp giọng nói tiếng Nhật độc nhất
├── docs/screenshots/*.png       # Ảnh banner & minh họa giao diện Retina @2x
└── install.sh                   # Script cài đặt tự động vào ~/.gemini/config/plugins/steins-gate
```

---

## Bản quyền

Mã nguồn phát hành theo giấy phép [MIT](LICENSE). Đây là dự án fan-made phi thương mại; nhân vật *Makise Kurisu*, biểu tượng *Amadeus* và nguyên tác *Steins;Gate / Steins;Gate 0* thuộc bản quyền của **MAGES. Inc., Chiyomaru Studio và Nitroplus**.
