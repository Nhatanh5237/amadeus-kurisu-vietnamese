# Amadeus Kurisu — Antigravity Plugin & MCP App (Steins;Gate 0)

![Amadeus Kurisu — Steins;Gate 0 Theme Banner](docs/screenshots/theme-home-screen.png)

Plugin tổng hợp lấy cảm hứng từ **Dự án Hiện thực hóa Hệ thống Amadeus (*Steins;Gate 0*)** dành cho **Google Antigravity** (phiên bản **`v5.8.0`**), đóng gói trọn vẹn trong một bundle duy nhất — không cần Node.js hay cài thêm thư viện Python ngoài:

- **13 Biểu cảm HD Sắc nét (Pixel-Locked, Zero-Jitter)**: Phục hồi độ phân giải cao toàn bộ nét vẽ cho cả tư thế chính diện (`575×820`) lẫn khoanh tay đủ cánh tay (`600×1032`) gồm **8 biểu cảm chính diện** (*Chính diện*, *Cười dịu*, *Nháy mắt `wink`*, *Cười tự tin `smug`*, *Suy tư `pensive`*, *Ngạc nhiên `surprised`*, chớp mắt & nói chuyện) và **5 biểu cảm khoanh tay** (*Tập trung*, *Khoanh tay cười tự tin `proud`*, *Nghiêm nghị `stern`*, chớp mắt & nói chuyện).
- **Center-Stage Full-Height MCP App (`Amadeus Kurisu`)**: Bố cục 1 cột tối giản tập trung hoàn toàn vào **Makise Kurisu cỡ lớn ngay chính giữa màn hình** (không có thẻ bên cạnh hay khung log cố định chiếm diện tích, hỗ trợ `hideFloatingComposer`), tương thích cả **Side Pane (`+`)** lẫn toàn màn hình ở **Sidebar**.
- **Ngăn nổi thông minh (Floating Expressions / Voice Deck / Telemetry Log)**: Bộ chọn biểu cảm (`Biểu cảm` / phím `E`), bảng **37 câu thoại** có bộ lọc (`Thoại` / phím `S`) và Nhật ký Telemetry (`Log` / phím `L`) chỉ bật nổi khi cần và tự đóng bằng `Esc` hoặc chạm nhân vật.
- **Chế độ Làm việc nghiêm túc (Serious Work Mode)**: Giao diện Research Mode tối giản không emoji thừa, hoạt ảnh Kurisu khoanh tay nghiêm túc (tự chớp mắt & cử động miệng theo giọng nói thật, không đỏ mặt khi giao tiếp), đồng hồ tập trung Pomodoro **`25m / 50m / 5m`** kèm thanh tiến độ hairline, nút `Reset`, tự nhắc đi ngủ khi làm khuya (`>= 22h`) và giọng thưởng khi hoàn tất phiên.
- **37 clip giọng Nhật + Voice Deck có bộ lọc & Thanh âm lượng**: Giải mã trực tiếp bằng Web Audio API `AnalyserNode` để khớp khẩu hình theo từng âm tiết; tích hợp bộ lọc **`Tất cả (37)` / `Làm việc (12)` / `Giao tiếp (25)`** gồm đầy đủ thoại làm việc (*Tin nhắn mới, Sắp họp, Phát hiện lỗi, Làm khuya, Nhắc tập trung, Động viên*) và thoại đặc trưng *Steins;Gate* (*Đã đợi cậu, Trợ lý, Nullpo!, My Fork & Mì ly, Dữ liệu ký ức ở bên cậu, Phần thưởng*), thanh chỉnh âm lượng (`Vol`) đồng bộ cả web lẫn `afplay`, hiệu ứng *Steins;Gate* và cơ chế chống lặp/chồng tiếng (`playGen`, `voiceNonce`, `fcntl.flock`).
- **Lifecycle Hooks (`hooks.json`)**: Tự động đồng bộ trạng thái phiên làm việc (`SessionStart`, `PreInvocation`, `PreToolUse`, `PostToolUse`, `Stop`) trực tiếp lên thẻ trạng thái (`ONLINE` / `THINKING` / `RUNNING` / `ERROR` / `FOCUS`) và nhật ký Telemetry có dấu thời gian.
- **Skill `/amadeus`**: Nhập vai **Amadeus Makise Kurisu** khi gọi `/amadeus`, hỗ trợ đầy đủ 37 giọng thoại, 12 mood HD & chuyển đổi `workMode` qua tool `amadeus_react`.
- **High-Contrast UI Theme (`Amadeus Kurisu`)**: Tông ma trận nhị phân đen-lam *Steins;Gate 0* độ tương phản cao (`16.4:1 – 18.2:1`), đồng hồ ống Nixie `1.048596`, logo Amadeus chính thức và nhân vật tự chớp mắt/nói chuyện trên màn hình **New chat**.

---

## MCP in Action (`v5.8.0 HD`)

### Full-Pane Sidebar — Giant Centered HD Kurisu (Proud Arms-Crossed Smile)
![Amadeus Kurisu MCP App in Full-Screen Center-Stage Mode](docs/screenshots/mcp-wide-sidebar.png)

### Interactive Side Pane Views & 13 HD Expressions

<table>
  <tr>
    <td align="center" width="50%">
      <strong>HD Serious Work Mode (Full Crossed Arms &amp; Pomodoro)</strong><br/>
      <img src="docs/screenshots/mcp-work-mode.png" alt="HD Serious Work Mode with Full Crossed Arms Kurisu and Pomodoro" width="400" />
    </td>
    <td align="center" width="50%">
      <strong>Normal Mode — New HD Amadeus Wink</strong><br/>
      <img src="docs/screenshots/mcp-normal-mode.png" alt="Normal Companion Mode with HD Winking Kurisu" width="400" />
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>Floating Expression Switcher (13 HD Sprites)</strong><br/>
      <img src="docs/screenshots/mcp-expressions.png" alt="Floating 13-Expression HD Switcher Overlay" width="400" />
    </td>
    <td align="center" width="50%">
      <strong>Floating 37-Clip Voice Deck &amp; Lip-Sync</strong><br/>
      <img src="docs/screenshots/mcp-soundboard.png" alt="Floating 37-Clip Japanese Voice Deck Overlay" width="400" />
    </td>
  </tr>
</table>

---

## Phím tắt nhanh (trong bảng Amadeus)

| Phím | Chức năng |
| --- | --- |
| `Space` | Nghe lại / Dừng câu thoại hiện tại |
| `W` | Bật / tắt chế độ **Serious Work Mode** |
| `P` | Bắt đầu / Tạm dừng đồng hồ **Pomodoro** |
| `E` | Bật / tắt ngăn nổi **Biểu cảm HD (13 sprite)** |
| `S` | Bật / tắt ngăn nổi **Voice Deck (37 thoại)** |
| `L` | Bật / tắt ngăn nổi **Telemetry Log** |
| `M` | Bật / tắt âm thanh giọng nói (`Voice`) |
| `Esc` | Đóng màn hình cuộc gọi / đóng ngăn nổi / dừng âm thanh |

---

## Cấu trúc thư mục

```text
amadeus-kurisu-antigravity/
├── plugin.json                    # Manifest plugin Antigravity (v5.8.0)
├── mcp_config.json                # Cấu hình MCP Server Python 3 (zero-dependency)
├── hooks.json                     # Cấu hình Lifecycle Hooks
├── bin/
│   └── amadeus-mcp-server.py      # MCP Server chuẩn JSON-RPC 2.0 (stdio + flock)
├── hooks/
│   └── amadeus-hook.py            # Hook đồng bộ trạng thái & phát giọng đơn luồng
├── skills/
│   └── amadeus/SKILL.md           # Slash command /amadeus (đủ 37 thoại & 12 mood)
├── themes/
│   └── future-gadget-lab.json     # Theme Dark độ tương phản cao (Amadeus Kurisu)
├── assets/
│   ├── amadeus-app.html           # Ứng dụng MCP App tự đóng gói (HTML/CSS/JS)
│   ├── home-bg.svg                # Nền New chat có Kurisu tự hoạt động
│   ├── chat-bg.svg                # Nền ma trận nhị phân khung chat
│   ├── pet-chat-column.svg        # Lớp bảo vệ tương phản cột đọc chữ
│   ├── logo.svg                   # Biểu tượng plugin
│   └── voices/*.m4a               # 37 clip giọng nói tiếng Nhật của Kurisu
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

Hoặc sao chép thủ công toàn bộ thư mục dự án (trừ `.git` và `docs`) vào `~/.gemini/config/plugins/steins-gate/`.

### Sau khi cài đặt
1. **Áp dụng Theme:** Vào **Settings > Appearance > Preset** (hoặc trang plugin **Amadeus Kurisu — Steins;Gate 0**) → chọn **Amadeus Kurisu**.
2. **Mở bảng tương tác:** Nhấn dấu **`+`** trên thanh **Side Pane** bên phải → chọn **Amadeus Kurisu** (hoặc mở toàn màn hình ở thanh **Sidebar** bên trái). Nếu là lần cài đầu tiên hoặc sau khi nâng cấp, làm mới **MCP Servers** hoặc khởi động lại Antigravity một lần.
3. **Trò chuyện cùng Amadeus:** Gõ `/amadeus` trong khung chat.

---

## Bản quyền & Tuyên bố miễn trừ trách nhiệm

Mã nguồn plugin, MCP Server, Hooks và giao diện web được phát hành theo giấy phép **MIT** (xem [LICENSE](./LICENSE)).

Đây là **dự án fan-made phi thương mại**. Các nhân vật (*Makise Kurisu*), biểu tượng (*Amadeus*), và nguyên tác *Steins;Gate / Steins;Gate 0* thuộc bản quyền của **MAGES. Inc., Chiyomaru Studio và Nitroplus**.
