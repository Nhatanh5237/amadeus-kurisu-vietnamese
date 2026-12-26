# Amadeus Kurisu — Antigravity Plugin & MCP App (Steins;Gate 0)

![Amadeus Kurisu — Steins;Gate 0 Theme Banner](docs/screenshots/theme-home-screen.png)

Plugin tổng hợp lấy cảm hứng từ **Dự án Hiện thực hóa Hệ thống Amadeus (*Steins;Gate 0*)** dành cho **Google Antigravity** (phiên bản **`v6.0.0`**), đóng gói trọn vẹn trong một bundle duy nhất — không cần Node.js hay cài thêm thư viện Python ngoài:

- **Tự động Gọi Báo Hoàn Tất Công Việc Quan Trọng / Tốn Thời Gian (Autonomous Amadeus Call)**: Theo dõi thời lượng thực thi, số bước công cụ, số tệp sửa và kết quả Build/Test ngay trong `hooks/amadeus-hook.py` và `amadeus_react(incomingCall=true)`. Khi hoàn thành tác vụ nặng hoặc quan trọng (`>= 45s`, `>= 5 bước`, `>= 3 tệp`, Build thành công nhiều bước hoặc phiên Deep Focus 50m), Kurisu sẽ **tự động bật màn hình cuộc gọi đến**, hiển thị tóm tắt thời gian/số bước, đổ chuông tối đa 6 hồi và phát ngẫu nhiên **3 câu thoại Nghe máy** (`call_accept_done/yahoo/praise`) hoặc **3 câu thoại Từ chối** (`call_decline_cut/busy/cruel`) — hỗ trợ phím nhanh `Enter` (Nghe máy) / `Esc` (Từ chối) và bật/tắt `AutoCall` trong bảng Log.
- **38 Clip Giọng Nhật Tinh Gọn (0 Trùng Lặp — Phủ 100% Tương Tác)**: Đã kiểm toán tương quan sóng âm loại bỏ hoàn toàn **11 clip cắt ghép trùng lặp** và bổ sung **12 clip mới** (*Chào buổi sáng, Nhắc lưu file, Hết giờ Pomodoro, Build thành công, Uống nước & nghỉ mắt, Nhiều task* cùng *6 clip Cuộc gọi Nghe máy/Từ chối*). 100% cả **38/38 clip** đều được gắn trực tiếp vào trải nghiệm hỏi đáp, làm việc, chăm sóc chủ động theo giờ, Pomodoro, Hooks và `/amadeus` — kèm **Voice Deck 4 tab** (`Tất cả 38` / `Làm việc 20` / `Cuộc gọi 6` / `Giao tiếp 12`).
- **Hệ Khung Mặt Phân Lớp Chuẩn Visual Novel (Layered Face Rig — 23 Lớp HD)**: Tách hoàn toàn **2 thân nền HD** (`575×820` chính diện & `600×1032` khoanh tay), **8 lớp mắt HD độc lập** và **13 lớp miệng 3 nấc HD** (`talk1 → talk2 → talk3`, góc nghiêng `-10.5°` riêng cho dáng khoanh tay). Khóa tọa độ bằng CSS `container-type: size` (`cqh/cqw`), loại bỏ bóng ma (`transition: none`), chớp mắt 4 khung mượt cho **cả 2 dáng** (kể cả khi đang nói) và giải mã khẩu hình **EMA + Hysteresis 3 nấc** (`65ms` cadence).
- **Center-Stage Full-Height MCP App (`Amadeus Kurisu`)**: Bố cục 1 cột tối giản tập trung hoàn toàn vào **Makise Kurisu cỡ lớn ngay chính giữa màn hình** (không có thẻ bên cạnh hay khung log cố định chiếm diện tích, hỗ trợ `hideFloatingComposer`), tương thích cả **Side Pane (`+`)** lẫn toàn màn hình ở **Sidebar**.
- **Ngăn nổi thông minh (Floating Expressions / Voice Deck / Telemetry Log)**: Bộ chọn biểu cảm (`Biểu cảm` / phím `E`), bảng **38 câu thoại độc nhất** có bộ lọc 4 nhóm (`Thoại` / phím `S`) và Nhật ký Telemetry kèm công tắc `AutoCall` (`Log` / phím `L`) chỉ bật nổi khi cần và tự đóng bằng `Esc` hoặc chạm nhân vật.
- **Chế độ Làm việc nghiêm túc & Chăm sóc chủ động**: Giao diện Research Mode tối giản không emoji thừa, hoạt ảnh Kurisu khoanh tay nghiêm túc (không đỏ mặt khi giao tiếp), đồng hồ tập trung Pomodoro **`25m / 50m / 5m`** kèm thanh tiến độ hairline (hết giờ phát `timer_done`, xong phiên Deep Focus `50m` tự động gọi), tự động nhắc chào buổi sáng, lưu file, uống nước/nghỉ mắt, sắp họp và nhắc đi ngủ khi làm khuya (`>= 22h`).
- **Lifecycle Hooks (`hooks.json`)**: Tự động đồng bộ trạng thái phiên làm việc (`SessionStart`, `PreInvocation`, `PreToolUse`, `PostToolUse`, `Stop`), nhận diện lỗi/build thành công/sửa nhiều tệp và tự động kích hoạt **Cuộc gọi Amadeus** khi hoàn thành công việc quan trọng hoặc tốn thời gian.
- **Skill `/amadeus`**: Nhập vai **Amadeus Makise Kurisu** khi gọi `/amadeus`, hỗ trợ đầy đủ **38 giọng thoại độc nhất**, 12 mood HD, chuyển đổi `workMode` và tự gọi qua `amadeus_react(incomingCall=true)`.
- **High-Contrast UI Theme (`Amadeus Kurisu`)**: Tông ma trận nhị phân đen-lam *Steins;Gate 0* độ tương phản cao (`16.4:1 – 18.2:1`), đồng hồ ống Nixie `1.048596`, logo Amadeus chính thức và nhân vật tự chớp mắt/nói chuyện trên màn hình **New chat**.

---

## MCP in Action (`v6.0.0 — Autonomous Call & 38 Unique Voices`)

### True Layered Face Rig — Independent Eyes, 3-Stage Lip-Sync & 4-Frame Dual-Pose Blinking
![Amadeus Kurisu v6.0.0 Live Chrome Layered Face Rig Filmstrip](docs/screenshots/mcp-face-rig-filmstrip.png)

### Full-Pane Sidebar — Giant Centered HD Kurisu (Build Success Celebration)
![Amadeus Kurisu MCP App in Full-Screen Center-Stage Mode](docs/screenshots/mcp-wide-sidebar.png)

### Interactive Side Pane Views, Autonomous Task-Completion Call & 38 Unique Voices

<table>
  <tr>
    <td align="center" width="50%">
      <strong>Autonomous Task-Completion Incoming Call (Auto-Call)</strong><br/>
      <img src="docs/screenshots/mcp-incoming-call.png" alt="Autonomous Amadeus Task-Completion Incoming Call Screen" width="400" />
    </td>
    <td align="center" width="50%">
      <strong>HD Serious Work Mode (Build OK, Tasks &amp; Pomodoro)</strong><br/>
      <img src="docs/screenshots/mcp-work-mode.png" alt="HD Serious Work Mode with Build Success and Pomodoro" width="400" />
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>Normal Mode — Independent Wink + Live Lip-Sync</strong><br/>
      <img src="docs/screenshots/mcp-normal-mode.png" alt="Normal Companion Mode with HD Winking and Speaking Kurisu" width="400" />
    </td>
    <td align="center" width="50%">
      <strong>Floating 38-Clip 4-Tab Voice Deck (Work / Call / Normal)</strong><br/>
      <img src="docs/screenshots/mcp-soundboard.png" alt="Floating 38-Clip 4-Tab Japanese Voice Deck Overlay" width="400" />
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
| `E` | Bật / tắt ngăn nổi **Biểu cảm HD (Layered Rig)** |
| `S` | Bật / tắt ngăn nổi **Voice Deck (38 thoại độc nhất)** |
| `L` | Bật / tắt ngăn nổi **Telemetry Log & AutoCall** |
| `M` | Bật / tắt âm thanh giọng nói (`Voice`) |
| `Enter` | **Nghe máy** khi có cuộc gọi Amadeus đến |
| `Esc` | **Từ chối cuộc gọi** / đóng ngăn nổi / dừng âm thanh |

---

## Cấu trúc thư mục

```text
amadeus-kurisu-antigravity/
├── plugin.json                    # Manifest plugin Antigravity (v6.0.0)
├── mcp_config.json                # Cấu hình MCP Server Python 3 (zero-dependency)
├── hooks.json                     # Cấu hình Lifecycle Hooks
├── bin/
│   └── amadeus-mcp-server.py      # MCP Server chuẩn JSON-RPC 2.0 (stdio + flock + AutoCall)
├── hooks/
│   └── amadeus-hook.py            # Hook đồng bộ trạng thái & tự động gọi khi xong việc nặng
├── skills/
│   └── amadeus/SKILL.md           # Slash command /amadeus (38 thoại độc nhất & AutoCall)
├── themes/
│   └── future-gadget-lab.json     # Theme Dark độ tương phản cao (Amadeus Kurisu)
├── assets/
│   ├── amadeus-app.html           # Ứng dụng MCP App tự đóng gói (HTML/CSS/JS)
│   ├── home-bg.svg                # Nền New chat có Kurisu tự hoạt động
│   ├── chat-bg.svg                # Nền ma trận nhị phân khung chat
│   ├── pet-chat-column.svg        # Lớp bảo vệ tương phản cột đọc chữ
│   ├── logo.svg                   # Biểu tượng plugin
│   └── voices/*.m4a               # 38 clip giọng Nhật độc nhất (0 trùng lặp)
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
