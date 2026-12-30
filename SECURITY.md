<div align="center">

# Chính sách Bảo mật (`Security Policy`)

**Security Policy & Threat Model — Amadeus Kurisu (*Steins;Gate 0*) `v7.4.0`**

**Tác giả & Người duy trì duy nhất (`Author & Sole Maintainer`):** [@quochoangngo911-dev](https://github.com/quochoangngo911-dev)

[![README](https://img.shields.io/badge/←_Trang_chủ-README.md-4cc2ff?style=flat-square)](README.md)
[![Contributing](https://img.shields.io/badge/Kỹ_thuật-CONTRIBUTING.md-4ade94?style=flat-square)](CONTRIBUTING.md)
[![Code of Conduct](https://img.shields.io/badge/Nguyên_tác-CODE__OF__CONDUCT.md-93a4b8?style=flat-square)](CODE_OF_CONDUCT.md)
[![Architecture](https://img.shields.io/badge/Đặc_tả-SCIENTIFIC__ARCHITECTURE-f08c2e?style=flat-square)](docs/SCIENTIFIC_ARCHITECTURE.md)
[![Zero Telemetry](https://img.shields.io/badge/Privacy-100%25_Local_%2F_Zero_Telemetry-4ade94?style=flat-square)](#3-kiến-trúc--biện-pháp-an-toàn-đã-tích-hợp)
[![Zero Dep](https://img.shields.io/badge/Supply_Chain-Python_3.9%2B_Stdlib_Only-ffd280?style=flat-square)](#3-kiến-trúc--biện-pháp-an-toàn-đã-tích-hợp)

[1. Phiên bản hỗ trợ](#1-phiên-bản-được-hỗ-trợ) · [2. Quy trình báo cáo](#2-quy-trình-báo-cáo-lỗ-hổng-bảo-mật) · [3. Biện pháp an toàn](#3-kiến-trúc--biện-pháp-an-toàn-đã-tích-hợp) · [4. Phạm vi & Ngoại lệ](#4-phạm-vi-áp-dụng--ngoại-lệ) · [5. Khuyến nghị người dùng](#5-khuyến-nghị-an-toàn-cho-người-dùng) · [English Summary](#english-summary--security-policy)

</div>

---

## 1. Phiên bản Được Hỗ trợ

Chỉ nhánh phát hành mới nhất trên `main` nhận bản vá bảo mật chủ động:

| Phiên bản | Trạng thái hỗ trợ | Ghi chú |
| :---: | :---: | :--- |
| **`7.4.x`** | ✅ **Đang hỗ trợ đầy đủ** | Bản phát hành hiện hành (`3.69 MiB` HTML, `9` unit test CI đa nền tảng, D-Mail/Worldline schema + Memory Backup validation) |
| **`7.3.x`** | ⚠️ **Khuyến nghị nâng cấp** | Nâng cấp lên `7.4.x` để nhận đầy đủ kiểm thử runtime & tính năng *Living Terminal* |
| **`<= 7.2.x`** | ❌ **Ngừng hỗ trợ** | Không còn nhận bản vá |

---

## 2. Quy trình Báo cáo Lỗ hổng Bảo mật

> [!IMPORTANT]
> **Không công khai lỗ hổng chưa được vá:** Nếu bạn phát hiện lỗ hổng bảo mật trong mã nguồn, bộ cài đặt hoặc giao diện WebView của dự án, vui lòng **không mở GitHub Issue công khai** hay thảo luận trên diễn đàn công cộng trước khi bản vá được phát hành.

### 2.1 Kênh Báo cáo Riêng tư

1. Truy cập tab **Security → Advisories → Report a vulnerability** trên kho GitHub chính thức:
   - https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity/security/advisories/new
2. Cung cấp đầy đủ thông tin để quá trình xác minh diễn ra nhanh nhất:
   - **Thành phần & tệp ảnh hưởng** *(ví dụ: `bin/amadeus-mcp-server.py`, `hooks/amadeus-hook.py`, `src/js/*`, `install.sh` / `install.ps1` / `uninstall.ps1`)*.
   - **Môi trường kiểm thử** *(hệ điều hành `macOS / Linux / Windows`, phiên bản Python, phiên bản Antigravity)*.
   - **Các bước tái hiện chi tiết hoặc PoC tối giản** *(vui lòng ẩn thông tin cá nhân và đường dẫn nhạy cảm nếu có)*.
   - **Đánh giá tác động** *(mức độ ảnh hưởng tới tệp cục bộ, tiến trình hoặc dữ liệu phiên)*.

### 2.2 Cam kết Thời gian Phản hồi

Dự án được duy trì độc lập bởi tác giả **[@quochoangngo911-dev](https://github.com/quochoangngo911-dev)** với lộ trình xử lý phối hợp (*Coordinated Vulnerability Disclosure*):

| Giai đoạn | Mục tiêu xử lý |
| :--- | :--- |
| **Xác nhận tiếp nhận báo cáo** | Trong vòng **`72 giờ`** kể từ khi nhận được báo cáo riêng tư |
| **Phân loại & đánh giá mức độ** | Trong vòng **`7 ngày`** kèm hướng khắc phục dự kiến |
| **Phát hành bản vá & công bố phối hợp** | Mục tiêu **`7 – 14 ngày`** đối với lỗ hổng mức *High / Critical*; ghi nhận công trạng trong [CHANGELOG.md](CHANGELOG.md) nếu người báo cáo đồng ý |

---

## 3. Kiến trúc & Biện pháp An toàn Đã Tích hợp

**Amadeus Kurisu — Steins;Gate 0** được thiết kế theo nguyên tắc **tối thiểu hóa bề mặt tấn công (`Minimal Attack Surface`)** và **100% vận hành cục bộ**:

| Lớp bảo vệ | Cơ chế thực thi thực tế trong kho mã nguồn | Tệp kiểm chứng |
| :--- | :--- | :--- |
| **Cô lập mạng & Zero-Telemetry** | Giao diện [assets/amadeus-app.html](assets/amadeus-app.html) (`3.69 MiB`) chạy trong WebView sandbox chuẩn **SEP-1865** với toàn bộ `56` giọng và `50` lớp WebP nhúng sẵn — **không gọi CDN, không tải font/script ngoài, không gửi dữ liệu phân tích hay mã đo lường ra Internet**. | [src/index.html](src/index.html), [docs/SCIENTIFIC_ARCHITECTURE.md](docs/SCIENTIFIC_ARCHITECTURE.md) |
| **Không phụ thuộc bên thứ ba** | Toàn bộ máy chủ MCP, Lifecycle Hooks, trình biên dịch và bộ kiểm định chạy thuần bằng **thư viện chuẩn Python `3.9+`** (`zero-dependency`), loại bỏ rủi ro chuỗi cung ứng từ `pip` hay `npm`. | [bin/amadeus-mcp-server.py](bin/amadeus-mcp-server.py), [hooks/amadeus-hook.py](hooks/amadeus-hook.py) |
| **An toàn tiến trình & tránh Command Injection** | Mọi lệnh con trong Python truyền qua danh sách đối số tường minh (`subprocess.run([...])` / `Popen([...])`, không bật `shell=True`). Trước khi gửi `SIGTERM` dừng `afplay` trên macOS, `_is_afplay_pid()` xác minh tên tiến trình qua `/bin/ps` để tránh tác động nhầm PID tái sử dụng. Bộ cài [install.sh](install.sh) dùng `shlex.quote`, còn [install.ps1](install.ps1) chỉnh JSON có cấu trúc bằng `ConvertFrom-Json` / `ConvertTo-Json`. | [bin/amadeus-mcp-server.py](bin/amadeus-mcp-server.py), [hooks/amadeus-hook.py](hooks/amadeus-hook.py), [install.sh](install.sh), [install.ps1](install.ps1) |
| **Toàn vẹn tệp trạng thái cục bộ** | Tệp trạng thái `amadeus_state.json` được ghi nguyên tử qua `tempfile.mkstemp()` + `os.replace()` bên trong khóa độc quyền POSIX `fcntl.flock`, ngăn hỏng tệp và tránh race condition giữa Hook và MCP Server. | [bin/amadeus-mcp-server.py](bin/amadeus-mcp-server.py), [hooks/amadeus-hook.py](hooks/amadeus-hook.py) |
| **Kiểm định đầu vào chặt chẽ** | Schema công cụ MCP áp dụng danh sách trắng (`VALID_MOODS`, `VALID_VOICES`, `action` enum, `additionalProperties: false` trên công cụ phía Agent) và kẹp độ dài/giá trị số cho toàn bộ trường trạng thái. | [bin/amadeus-mcp-server.py](bin/amadeus-mcp-server.py) |
| **Toàn vẹn biên dịch xác định (SHA-256)** | Tệp biên dịch `assets/amadeus-app.html` được đối chiếu khớp byte-for-byte (**SHA-256**) với mã nguồn đọc được trong `src/` thông qua `python3 scripts/build.py --check` và tự động kiểm chứng trên **GitHub Actions CI** (`Ubuntu` & `Windows`). | [scripts/build.py](scripts/build.py), [scripts/verify.py](scripts/verify.py), [.github/workflows/verify.yml](.github/workflows/verify.yml) |
| **Kiểm soát quyền riêng tư cục bộ** | Dữ liệu phiên và nhật ký tương tác `salieri` (`<= 120` mục, cắt ngắn chuỗi `<= 200` ký tự) chỉ lưu cục bộ trong `~/.gemini/config/plugins/steins-gate/.data` — người dùng có thể xóa sạch bất cứ lúc nào bằng mã `Der Alte würfelt nicht` hoặc gỡ toàn bộ thư mục qua [uninstall.sh](uninstall.sh) / [uninstall.ps1](uninstall.ps1). | [bin/amadeus-mcp-server.py](bin/amadeus-mcp-server.py), [uninstall.sh](uninstall.sh), [uninstall.ps1](uninstall.ps1) |

---

## 4. Phạm vi Áp dụng & Ngoại lệ

| Phân loại | Nội dung cụ thể |
| :--- | :--- |
| **Thuộc phạm vi bảo mật (`In Scope`)** | • Lỗi *Command Injection*, *Path Traversal*, *Arbitrary File Write/Delete* hoặc khai thác symlink trong `bin/amadeus-mcp-server.py`, `hooks/amadeus-hook.py`, `install.sh`, `install.ps1`, `uninstall.sh`, `uninstall.ps1`.<br>• Lỗi *XSS / DOM Injection* bên trong giao diện `src/` → `assets/amadeus-app.html` khi hiển thị dữ liệu từ Agent, log hoặc tên mục tiêu.<br>• Hành vi rò rỉ dữ liệu ra mạng ngoài hoặc lưu trữ trái phép bí mật/khóa xác thực người dùng. |
| **Ngoài phạm vi (`Out of Scope`)** | • Màn hình đăng nhập `USER ID: Salieri` và các mã cốt truyện phía giao diện (`Der Alte würfelt nicht`, `christina`, `nullpo`) là **tính năng trải nghiệm mô phỏng nguyên tác *Steins;Gate 0***, **không phải** cơ chế xác thực mật mã hay ranh giới kiểm soát truy cập.<br>• Lỗi hiển thị CSS, chính tả, căn chỉnh biểu cảm hoặc yêu cầu tính năng mới *(vui lòng mở GitHub Issue thông thường)*.<br>• Lỗ hổng thuộc bản thân ứng dụng nền Google Antigravity, hệ điều hành hoặc trình duyệt WebView. |

---

## 5. Khuyến nghị An toàn cho Người dùng

1. **Cài đặt từ nguồn chính thức:** Chỉ sao chép và cài đặt plugin từ kho chính thức `https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity`.
2. **Tự kiểm chứng tính toàn vẹn trước khi cài:** Bạn có thể chạy bộ kiểm định nguồn mở cục bộ trước khi thực thi `./install.sh` hoặc `.\install.ps1` để xác nhận `assets/amadeus-app.html` khớp hoàn toàn với mã nguồn `src/`:
   ```bash
   python3 scripts/build.py --check && python3 scripts/verify.py
   ```
3. **Thận trọng khi chia sẻ nhật ký xuất ra:** Tệp nhật ký thử nghiệm `Salieri` xuất ra dạng `.txt` lưu tên mục tiêu phiên làm việc và tóm tắt hoạt động; hãy rà soát và che thông tin dự án nội bộ trước khi chia sẻ công khai.
4. **Gỡ cài đặt sạch khi không sử dụng:** Dùng `./uninstall.sh` *(macOS/Linux)* hoặc `.\uninstall.ps1` *(Windows)* để xóa hoàn toàn tệp plugin lẫn dữ liệu trạng thái `.data` cục bộ.

---

## English Summary — Security Policy

- **Supported Version:** `7.3.x` (actively maintained by sole author **@quochoangngo911-dev**). Older `<= 7.1.x` releases are unsupported.
- **Private Vulnerability Reporting:** Please **do not** open a public GitHub Issue for unpatched security vulnerabilities. Submit reports privately via [GitHub Security Advisories](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity/security/advisories/new) (`Security → Advisories → Report a vulnerability`). Target acknowledgment is within **72 hours**, with coordinated patching in **7–14 days** for High/Critical issues.
- **Security Architecture:** 100% local & offline-first (`Zero Telemetry`, no external CDNs, Python `3.9+` standard library only), atomic `fcntl.flock` + `os.replace` state persistence, PID-verified `afplay` signaling, no `shell=True` subprocesses, structured JSON config updates in installers, and CI-enforced SHA-256 parity (`scripts/build.py --check`) between readable `src/` and compiled `assets/amadeus-app.html`.
- **Non-Security Lore Elements:** The *Steins;Gate 0* Login Gate (`Salieri`) and override/easter-egg passphrases (`Der Alte würfelt nicht`, `christina`, `nullpo`) are canonical UI experiences—not cryptographic access controls—and are out of scope for security advisories.

---

*El Psy Kongroo.*
