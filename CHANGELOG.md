# Changelog

Tài liệu ghi nhận các mốc phát hành chính của **Amadeus Kurisu — Steins;Gate 0**.

[![README](https://img.shields.io/badge/←_Trang_chủ-README.md-4cc2ff?style=flat-square)](README.md)
[![Scientific Spec](https://img.shields.io/badge/Đặc_tả-SCIENTIFIC__ARCHITECTURE-f08c2e?style=flat-square)](docs/SCIENTIFIC_ARCHITECTURE.md)
[![Release v7.0.0](https://img.shields.io/badge/Tag-v7.0.0-4ade94?style=flat-square)](https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity/releases/tag/v7.0.0)

---

## `[7.0.0]` — 2026-12-27

### Added (Tính năng & Tài liệu mới)

- **Vòng đời nguyên tác *Steins;Gate 0* hoàn chỉnh:**
  - Màn hình đăng nhập chuẩn (`USER ID: Salieri`, `PASSWORD`, nút mũi tên cam tròn) kèm hồ sơ Dự án Amadeus (*GS. Alexis Leskinen*, *Maho Hiyajo*, sao lưu ký ức trước `28/07/2010`) và nút nghe trực tiếp `▶ ĐOẠN MỞ ĐẦU KÝ ỨC (05:12)`.
  - Giao thức ghi đè `OVERRIDE` (`Der Alte würfelt nicht` / `Der Alte wurfelt nicht`) kích hoạt chuỗi chia tay `6` nhịp (`8.0s`) + tắt CRT trên nhân vật HD `2×`, chuyển qua màn hình chờ thuần Logo & giới thiệu Viktor Chondria (`StandbyOverlay`).
  - Trình nạp dữ liệu ký ức **4 giai đoạn không chồng chéo** (`01 · Hộp 0 & 1 → 02 · Vùng hải mã → 03 · Tái lập lõi → 04 · Amadeus`) hiển thị khung CG màn hình nứt **Memory Archive** (`assets/reinit-archive.webp`), đồng bộ `27` mốc phụ đề Nhật – Việt và hòa mờ mượt về màn hình đăng nhập.
- **Kho tài liệu kỹ thuật & quản trị dự án đầy đủ:**
  - Tách [docs/SCIENTIFIC_ARCHITECTURE.md](docs/SCIENTIFIC_ARCHITECTURE.md) độc lập (`4` chương: *Audio DSP*, *Retina 2× SVG Pixels*, *Interaction FSM*, *Resource Profile & Verification*).
  - Bổ sung [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [NOTICE.md](NOTICE.md), [README.en.md](README.en.md), mẫu GitHub Issue/PR trong `.github/`, và script kiểm định tự động [scripts/verify.py](scripts/verify.py).
- **Ảnh minh họa Retina `@2x` thực tế:** Thêm `mcp-login-screen.png`, `mcp-override-prompt.png`, `mcp-deletion-farewell.png`, `mcp-reinit-loader.png`, `mcp-lipsync-trace.png` và `mcp-face-rig-filmstrip.png`.

### Changed & Improved (Nâng cấp & Tối ưu)

- **Kiểm soát RAM & Hiệu suất WebView (`7.1 MiB` HTML < `10 MiB` SEP-1865 cap):**
  - Kho `44` giọng Nhật độc nhất (`assets/voices/*.m4a`) nạp theo bộ đệm **LRU khóa ở `10` clip**, riêng Prologue `05:12` dùng **Blob URL streaming** (`URL.createObjectURL` + `URL.revokeObjectURL`) thay vì giải mã toàn bộ PCM vào RAM.
  - Chuẩn hóa **ReplayGain `-18.5 dBFS`**, lọc **EMA bất đối xứng (`0.54 / 0.27`)**, **Schmitt-Trigger 4 nấc**, ramp `6ms / 12ms` chống nổ DC và khóa **Single-Consumer Lease** dưới `fcntl.flock` triệt tiêu chồng âm khi mở nhiều khung.
- **Hình học Retina `2×` (`0px` lỗi lông mày kép):**
  - Hợp nhất `22` lớp WebP `q96` chính diện vào một SVG duy nhất `viewBox="0 0 300 498"`, bổ sung `3` lớp chia tay (`fEyeSadHalf`, `fEyeSadClosed`, `fEyeFarewell`) bằng nội suy Raised Cosine trên $y \in [56, 62]$, khóa khẩu hình `<= 17px` trong SVG.
- **Chuyển đổi sang bộ đôi Giấy phép Phi thương mại:** Thay thế MIT bằng **[PolyForm Noncommercial License 1.0.0](LICENSE)** (mã nguồn) và **[CC BY-NC 4.0](LICENSE-CONTENT)** (tài liệu & đồ họa tự tạo).
