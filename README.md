# Amadeus Kurisu — Antigravity Plugin & MCP App (Steins;Gate 0)

![Amadeus Kurisu — Steins;Gate 0 Theme Banner](docs/screenshots/theme-home-screen.png)

Plugin tổng hợp lấy cảm hứng từ **Dự án Hiện thực hóa Hệ thống Amadeus (*Steins;Gate 0*)** dành cho **Google Antigravity**, đóng gói trọn vẹn trong một bundle duy nhất (không cần Node.js hay cài thêm thư viện Python ngoài):

- **Interactive MCP App (`Amadeus Kurisu`)**: Mở trực tiếp ở khung phụ **Side Pane (`+`)** hoặc toàn màn hình ở **Sidebar**, chạy trên giao thức SEP-1865 (`text/html;profile=mcp-app`) với MCP Server Python 3 thuần (`bin/amadeus-mcp-server.py`).
- **Chế độ Làm việc nghiêm túc (Serious Work Mode)**: Giao diện Research Mode tối giản không emoji thừa, hoạt ảnh Kurisu khoanh tay nghiêm túc (tự chớp mắt & cử động miệng theo giọng nói thật, không đỏ mặt khi giao tiếp), đồng hồ tập trung Pomodoro `25m / 5m` và 6 câu thoại làm việc chuyên biệt.
- **25 clip giọng Nhật + Lip-sync & Sóng âm thời gian thực**: Giải mã trực tiếp bằng Web Audio API `AnalyserNode` để khớp khẩu hình theo từng âm tiết, kèm bộ hiệu ứng âm thanh tổng hợp *Steins;Gate* (Dk Pepper, Time Leap, Nixie Relay, chuông cuộc gọi Amadeus) và cơ chế chống lặp/chồng tiếng (`playGen`, `voiceNonce`, `fcntl.flock`).
- **Lifecycle Hooks (`hooks.json`)**: Tự động đồng bộ trạng thái phiên làm việc (`SessionStart`, `PreInvocation`, `PreToolUse`, `PostToolUse`, `Stop`) sang bảng Amadeus (kèm tùy chọn phát giọng qua `afplay` trên macOS).
- **Skill `/amadeus`**: Nhập vai **Amadeus Makise Kurisu** khi bạn chủ động gọi `/amadeus` và cho phép trợ lý tự điều khiển biểu cảm + giọng nói trong Side Pane qua tool `amadeus_react`.
- **High-Contrast UI Theme (`Amadeus Kurisu`)**: Tông ma trận nhị phân đen-lam *Steins;Gate 0* độ tương phản cao (`16.4:1 – 18.2:1`), đồng hồ ống Nixie `1.048596`, logo Amadeus chính thức và nhân vật tự chớp mắt/nói chuyện trên màn hình **New chat**.

---

## MCP in Action

### Full-Pane Sidebar — Research Mode & Live Hooks
![Amadeus Kurisu MCP App in Wide Sidebar Mode](docs/screenshots/mcp-wide-sidebar.png)

### Interactive Side Pane Views

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Serious Work Mode (Pomodoro &amp; Research)</strong><br/>
      <img src="docs/screenshots/mcp-work-mode.png" alt="Serious Work Mode with Pomodoro and Arms-Crossed Kurisu" width="400" />
    </td>
    <td align="center" width="50%">
      <strong>Normal Companion Mode &amp; Worldline Shift</strong><br/>
      <img src="docs/screenshots/mcp-normal-mode.png" alt="Normal Companion Mode with Interactive Actions and Worldline Divergence" width="400" />
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>25-Clip Japanese Voice Soundboard</strong><br/>
      <img src="docs/screenshots/mcp-soundboard.png" alt="25-Clip Japanese Voice Soundboard Drawer" width="400" />
    </td>
    <td align="center" width="50%">
      <strong>Amadeus Incoming Call Simulator</strong><br/>
      <img src="docs/screenshots/mcp-incoming-call.png" alt="Amadeus Incoming Call Overlay" width="400" />
    </td>
  </tr>
</table>

---

## Cấu trúc thư mục

```text
amadeus-kurisu-antigravity/
├── plugin.json                    # Manifest plugin Antigravity
├── mcp_config.json                # Cấu hình MCP Server Python 3 (zero-dependency)
├── hooks.json                     # Cấu hình Lifecycle Hooks
├── bin/
│   └── amadeus-mcp-server.py      # MCP Server chuẩn JSON-RPC 2.0 (stdio)
├── hooks/
│   └── amadeus-hook.py            # Hook đồng bộ trạng thái & phát giọng đơn luồng
├── skills/
│   └── amadeus/SKILL.md           # Slash command /amadeus
├── themes/
│   └── future-gadget-lab.json     # Theme Dark độ tương phản cao (Amadeus Kurisu)
├── assets/
│   ├── amadeus-app.html           # Ứng dụng MCP App tự đóng gói (HTML/CSS/JS)
│   ├── home-bg.svg                # Nền New chat có Kurisu tự hoạt động
│   ├── chat-bg.svg                # Nền ma trận nhị phân khung chat
│   ├── pet-chat-column.svg        # Lớp bảo vệ tương phản cột đọc chữ
│   ├── logo.svg                   # Biểu tượng plugin
│   └── voices/*.m4a               # 25 clip giọng nói tiếng Nhật của Kurisu
├── docs/
│   └── screenshots/*.png          # Ảnh minh họa MCP App & Theme
└── install.sh                     # Script cài đặt nhanh vào ~/.gemini/config/plugins/steins-gate
```

---

## Yêu cầu

- **Google Antigravity** (Desktop App)
- **Python 3.9+** (`/usr/bin/python3`, không cần `pip install`)
- macOS hoặc Linux *(trên Windows, chỉnh đường dẫn `/usr/bin/python3` trong `mcp_config.json` và `hooks.json` thành `python`)*

---

## Cài đặt nhanh

```bash
git clone https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity.git amadeus-kurisu-antigravity
cd amadeus-kurisu-antigravity
chmod +x install.sh
./install.sh
```

Hoặc sao chép thủ công toàn bộ thư mục dự án (trừ `.git`) vào `~/.gemini/config/plugins/steins-gate/`.

### Sau khi cài đặt
1. **Áp dụng Theme:** Vào **Settings > Appearance > Preset** (hoặc trang plugin **Amadeus Kurisu — Steins;Gate 0**) → chọn **Amadeus Kurisu**.
2. **Mở bảng tương tác:** Nhấn dấu **`+`** trên thanh **Side Pane** bên phải → chọn **Amadeus Kurisu** (hoặc chọn ở thanh **Sidebar** bên trái). Nếu là lần cài đầu tiên, làm mới **MCP Servers** hoặc khởi động lại Antigravity một lần.
3. **Trò chuyện cùng Amadeus:** Gõ `/amadeus` trong khung chat.

---

## Bản quyền & Tuyên bố miễn trừ trách nhiệm

Mã nguồn plugin, MCP Server, Hooks và giao diện web được phát hành theo giấy phép **MIT** (xem [LICENSE](./LICENSE)).

Đây là **dự án fan-made phi thương mại**. Các nhân vật (*Makise Kurisu*), biểu tượng (*Amadeus*), và nguyên tác *Steins;Gate / Steins;Gate 0* thuộc bản quyền của **MAGES. Inc., Chiyomaru Studio và Nitroplus**.
