## Tóm tắt Thay đổi (`Summary`)

<!-- Mô tả ngắn gọn phạm vi thay đổi trong Pull Request này. -->

## Danh mục Kiểm tra Bắt buộc (`Pre-Flight Checklist`)

- [ ] Đã chạy kiểm định tự động: `python3 scripts/verify.py` (không báo lỗi).
- [ ] Giữ nguyên quy tắc `zero-dependency` (`Python 3.9+` stdlib, `assets/amadeus-app.html <= 10 MiB`, không CDN ngoài mạng).
- [ ] Đã bảo toàn hệ tọa độ SVG `300×498` (`0px` lỗi lông mày kép, khẩu hình `<= 17px`, không gắn `transform` lên `#kurisuRig`).
- [ ] Không phá vỡ khóa đơn-khách `fcntl.flock`, `ReplayGain`, `LRU Cache = 10` hoặc luồng `systemPurged`.
- [ ] Đã cập nhật đồng bộ [docs/SCIENTIFIC_ARCHITECTURE.md](../docs/SCIENTIFIC_ARCHITECTURE.md) (nếu thay đổi DSP / điểm ảnh / FSM).
- [ ] Tuân thủ [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md) (*tôn trọng nguyên tác Steins;Gate 0*, *PolyForm Noncommercial 1.0.0* cho mã nguồn, *CC BY-NC 4.0* cho tài liệu/đồ họa).

## Bằng chứng Kiểm thử (`Evidence / Screenshots`)

<!-- Dán kết quả chạy `python3 scripts/verify.py` và ảnh chụp @2x (360px / Full Sidebar) nếu thay đổi giao diện. -->
