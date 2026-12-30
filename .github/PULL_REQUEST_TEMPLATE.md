## Tóm tắt Thay đổi (`Summary`)

<!-- Mô tả ngắn gọn phạm vi thay đổi trong Pull Request này. -->

## Danh mục Kiểm tra Bắt buộc (`Pre-Flight Checklist`)

- [ ] Đã biên dịch lại & xác minh khớp SHA-256: `python3 scripts/build.py --check`.
- [ ] Đã vượt qua toàn bộ kiểm định: `python3 scripts/verify.py` và `python3 scripts/test_runtime.py` (`9/9` unit test).
- [ ] Giữ nguyên quy tắc `zero-dependency` (`Python 3.9+` stdlib, `assets/amadeus-app.html <= 10 MiB`, không CDN ngoài mạng, Prologue `05:12` tải lười qua MCP `get_prologue`).
- [ ] Đã bảo toàn hệ tọa độ SVG `300×498` (`0px` lỗi lông mày kép trên `50` lớp WebP / `4` tư thế, khẩu hình `<= 17px`, không gắn `transform` lên `#kurisuRig`).
- [ ] Không phá vỡ khóa đơn-khách `fcntl.flock`, `ReplayGain`, `LRU Cache = 10`, `D-Mail` / `Worldline History` hoặc luồng `systemPurged`.
- [ ] Đã cập nhật đồng bộ [docs/SCIENTIFIC_ARCHITECTURE.md](../docs/SCIENTIFIC_ARCHITECTURE.md) và chạy `python3 scripts/visual_test.py` (`280px–520px`) nếu thay đổi giao diện / DSP / điểm ảnh / FSM.
- [ ] Tuân thủ [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md) (*tôn trọng nguyên tác Steins;Gate 0*, *PolyForm Noncommercial 1.0.0* cho mã nguồn, *CC BY-NC 4.0* cho tài liệu/đồ họa).

## Bằng chứng Kiểm thử (`Evidence / Screenshots`)

<!-- Dán kết quả chạy `verify.py` + `test_runtime.py` và ảnh chụp @2x (280px / 320px / 520px / Full Sidebar) nếu thay đổi giao diện. -->
