# Changelog

Tài liệu ghi nhận các mốc phát hành chính của **Amadeus Kurisu — Steins;Gate 0**.

[![README](https://img.shields.io/badge/←_Trang_chủ-README.md-4cc2ff?style=flat-square)](README.md)
[![Scientific Spec](https://img.shields.io/badge/Đặc_tả-SCIENTIFIC__ARCHITECTURE-f08c2e?style=flat-square)](docs/SCIENTIFIC_ARCHITECTURE.md)
[![Release v7.2.0](https://img.shields.io/badge/Version-v7.2.0-4ade94?style=flat-square)](CHANGELOG.md)

---

## `[7.2.0]` — 2026-12-28

### Added (12 giọng mới, Tư thế Nghỉ giải lao Cà phê & 5 hoạt động tương tác)

- **Mở rộng lên `56` giọng Nhật độc nhất (`+12` tệp AAC-LC mới tách chính xác từng khoảng lặng với `12ms` soft fade):**
  - *Lập trình & Debug (`6`):* `git_push_done`, `test_passed_all`, `deep_debug`, `refactor_clean`, `coffee_break`, `welcome_back`.
  - *Nguyên tác Steins;Gate 0 & Salieri (`6`):* `salieri_check`, `maho_mention`, `channeler_slip`, `streak_milestone`, `memory_question`, `amadeus_goodnight` — kèm đầy đủ `56/56` phụ đề Nhật – Việt – Anh.
- **Tư thế thứ 4 — `Coffee Break Pose` (`poseBreak`):** `6` lớp **Retina `2×` WebP `q96`** trên không gian SVG `300×498` (`bBaseImg`, `bEyeHalf`, `bEyeClosed`, `bMouthTalk1..3`), tự kích hoạt khi bấm *Nghỉ ngơi*, bắt đầu phiên Pomodoro `5m Break` hoặc chạm ly cà phê `.hit-mug`.
- **Mục tiêu phiên làm việc (`Current Experiment Goal`):** Nhập và theo dõi 1 mục tiêu tập trung ngay trong Telemetry & pill mảnh góc trên; bấm hoàn thành (`✓`) kích hoạt nụ cười `thinking_insight`, cộng mốc *Salieri Memory Arc* và hội tụ Nixie về `1.048596`.
- **Chế độ Giải cứu Debug (`3-Error Debug Rescue`):** Tự động hiện nút **`Phân tích lỗi cùng Kurisu`** khi gặp `>= 3` lỗi liên tiếp, chuyển tư thế `thinking` + `deep_debug` và gửi sẵn lệnh khoanh vùng 3 bước sang `/amadeus`.
- **Nhịp sinh học Ngày/Đêm (`Circadian Lab Ambience`) & Đón quay lại (`AFK Welcome-Back`):** Tông ánh sáng ma trận đổi êm theo 4 khung giờ (`morning` / `day` / `evening` / `night`), tự chào mừng `welcome_back` khi quay lại sau `>= 25` phút AFK.
- **Easter Eggs chuẩn *Steins;Gate*:** Nhấn `3` lần liên tiếp vào ống Nixie kích hoạt hiệu ứng **Reading Steiner** (`0.571024 Alpha → 1.048596 Steins Gate`), cùng mật khẩu ẩn `christina` và `nullpo` ngay tại màn hình đăng nhập.
- **Tối giản hóa toàn diện giao diện & khắc phục lỗi cắt chữ khung hẹp (`360px`):**
  - Thu gọn thanh trên về **1 hàng siêu mảnh** (`Logo · Trạng thái · Nixie · Work · SVG Loa`), gộp `Nghe lại / Dừng` thành 1 nút `▶ / ■` và gom `Pomodoro`, `Voice/SFX`, `Call`, `Hook`, `Sub`, `Quiet`, `DND`, `Eco`, `Mục tiêu`, `Ký ức Salieri` gọn gàng vào ngăn Menu (`☰`).
  - Xóa sạch toàn bộ lớp chữ thừa đè lên sân khấu nhân vật (`stage-meta`, `stage-hint`, scanline/brackets) và thu gọn thanh nút dưới về **1 hàng duy nhất**, giúp diện tích hiển thị nhân vật **tăng `+54%` chiều cao** và đạt `0px` tràn ngang trên cả khung `360px` lẫn `520px`.

### Optimized & Fixed (Giảm `-56.2%` dung lượng gói SEP-1865 & Đồng bộ tài liệu)

- **Giảm dung lượng `assets/amadeus-app.html` từ `8.14 MiB` xuống `3.57 MiB` (`-56.2%`, chỉ còn `35.7%` trần `10 MiB` SEP-1865, dư địa `6.43 MiB`):**
  - **Tải lười đoạn mở đầu stereo `05:12` theo yêu cầu qua MCP (`amadeus_sync(action="get_prologue")`)**: loại bỏ hoàn toàn `3.35 MiB` Base64 `PROLOGUE_AUDIO_B64` khỏi HTML trong khi giữ nguyên chất lượng stereo gốc `2.51 MiB` trên đĩa và thêm fallback timeline mượt khi mở độc lập qua `file://`.
  - **Chuẩn hóa toàn bộ `56` giọng thoại mono sang `48 kbps` `32 kHz` AAC-LC**: giảm `assets/voices/*.m4a` từ `2.45 MiB` → `1.65 MiB` (`-32.8%`, `VOICE_B64` trong HTML còn `2.20 MiB`) mà vẫn giữ trọn độ rõ giọng nói tiếng Nhật.
  - **Khử trùng lặp Logo Amadeus (`-153 KB`)**: xóa `src/sprites/ui/brandLogo.png` từng bị nhúng `2×` và tái sử dụng một bản `AMADEUS_OFFICIAL_LOGO` WebP (`22 KB`) duy nhất cho toàn bộ Topbar, Call, Login, Override, Standby & Memory Loader; kèm nén gọn CSS/HTML/JSON an toàn trong `scripts/build.py`.
  - Tổng gói cài đặt runtime giảm còn **`8.29 MiB`** (nhẹ hơn cả `v7.0.0` `12.16 MiB` dù tăng lên `56` giọng và `4` tư thế Retina `2×`).
- **Sửa toàn bộ số liệu tồn đọng & thêm chốt kiểm tra tự động trong `scripts/verify.py`:** Đồng bộ `56` giọng, `3.57 MiB`, `8.29 MiB`, `v7.2.0` trên toàn bộ `README.md` *(xóa dòng trùng `44 giọng`)*, `README.en.md`, `CONTRIBUTING.md`, `docs/SCIENTIFIC_ARCHITECTURE.md`, `skills/amadeus/SKILL.md` và `bin/amadeus-mcp-server.py`, đồng thời thêm kiểm tra chống lệch số liệu tài liệu & chống nhúng lại Prologue vào CI `scripts/verify.py`.
- **Khắc phục triệt để GitHub Actions CI & Chuẩn hóa đa nền tảng Windows / macOS / Linux:**
  - Chuyển ma trận CI `.github/workflows/verify.yml` từ `ubuntu-latest` + `3.9` *(lỗi vì Ubuntu 26.04 bỏ bản dựng Python 3.9)* sang **4 job đa nền tảng xanh 100%**: `Ubuntu 24.04 · Python 3.9`, `Ubuntu Latest · Python 3.12`, `Ubuntu Latest · Python 3.13`, và `Windows Latest · Python 3.12` — tích hợp smoke test MCP JSON-RPC `get_prologue` & kiểm thử vòng lặp `install`/`uninstall` trên cả Linux lẫn Windows.
  - Gỡ bỏ hoàn toàn `/usr/bin/python3` hardcode trong `mcp_config.json` & `hooks.json` sang `python3` di động; nâng cấp `install.sh` và `install.ps1` tự kiểm chứng Python `3.9+` (tránh stub Microsoft Store trên Windows, cấu hình JSON an toàn cho đường dẫn có dấu cách), thêm UTF-8 stdio `reconfigure` cho Windows, thêm `.gitattributes` giữ SHA-256 LF đồng nhất và bổ sung **[uninstall.ps1](uninstall.ps1)** *(hỗ trợ `-KeepData`, đồng bộ với `uninstall.sh --keep-data`)*.
- **Bổ sung Chính sách Bảo mật ([SECURITY.md](SECURITY.md)):** Hoàn thiện tab **Security** trên GitHub với quy trình báo cáo riêng tư qua GitHub Security Advisories, bảng phiên bản hỗ trợ, mô hình bảo vệ Zero-Telemetry / Zero-Dependency / SHA-256 build parity, phạm vi lỗ hổng và khuyến nghị an toàn cho người dùng *(kiểm định tự động trong `scripts/verify.py`)*.
- **Tối ưu độ tự nhiên nhân vật & trải nghiệm tương tác (`Spring Physics` + `Formant Lip-Sync`):**
  - Hợp nhất chuyển động chuột, lắc đầu tự nhiên (`poseThinking` / `poseBreak`) và gật đầu theo ngữ điệu vào bộ lò xo giảm chấn (`damped spring`) trên `#kurisuMotion` *(loại bỏ hoàn toàn inline `transform` vi phạm trên `#kurisuRig`, tự ngủ về `0%` CPU khi tĩnh)*.
  - Nâng cấp khẩu hình trộn dải formant giọng nói người (`~280 Hz – 3.4 kHz`, `28%`) + khép miệng nhạy hơn khi ngắt câu (`alpha_silence = 0.38`), mở rộng chớp mắt ẩn đổi mày sang `poseCrossed` (`open ↔ stern`) và `poseFront`, thêm chu kỳ mỉm cười thư giãn cho `poseBreak`, và vá lỗi thiếu vùng chạm `.hit-head` / `.hit-face` / `.hit-coat` của `poseBreak`.
  - Vá lỗi `stopVoice` làm mất định dạng phụ đề `JP+EN` / `Chỉ JP`, bổ sung nhịp đánh chữ Visual Novel tự thích ứng dấu câu (`、。！？…`) kèm bấm vào khung thoại để hiện nhanh toàn câu, bấm vùng trống đóng ngăn kéo không chạm nhầm Kurisu, cập nhật `appInfo.version = 7.2.0` và dọn CSS cũ dư thừa.

---

## `[7.1.0]` — 2026-12-28

### Added (Tính năng & Kiến trúc mới)

- **Kiến trúc mã nguồn mô-đun (`src/`) & Trình biên dịch `scripts/build.py`:** Tách `assets/amadeus-app.html` thành `src/index.html`, `src/styles.css`, `5` mô-đun JS (`src/js/01_config.js` → `05_cinematics.js`) và `43` lớp đồ họa WebP/PNG trong `src/sprites/`, đóng gói xác định (SHA-256 parity) kèm chế độ `--check` cảnh báo trần dung lượng SEP-1865 (`< 10 MiB`).
- **Tư thế Suy nghĩ tương tác (`Thinking Pose`) & Nụ cười tự nhiên Duchenne (*Steins;Gate 0*):**
  - Bổ sung `10` lớp **Retina `2×` WebP `q96`** trên cùng không gian SVG `300×498` (`eyeBox` `244×112 px` / `x="80" y="92" width="122" height="56"`): `tBaseImg`, `tEyeHalf` *(khóa lông mày Raised-Cosine `0px`)*, `tEyeClosed`, `tEyeForward`, `tEyeSmileOpen`, `tEyeSmileClosed`, `tMouthSmile` (`16.5×3.5 px` chuẩn ảnh mẫu) và `3` khẩu hình nói tiết chế (`tMouthTalk1..3 <= 17px`).
  - Tự động ẩn pha giãn/cau lông mày bên trong nhịp chớp mắt cho **cả tư thế chính diện (`front`) lẫn tư thế suy nghĩ (`thinking`)**, kèm nhịp lắng chuyển tư thế mượt `140ms` (`poseSettle`) không gây bóng ma `.face-patch`.
  - Đồng bộ tự động với [hooks/amadeus-hook.py](hooks/amadeus-hook.py): chuyển im lặng sang `thinking` khi Agent đang đọc/tìm kiếm/phân tích và chuyển sang `thinking_insight` khi phát hiện lỗi hoặc xử lý sạch lỗi.
- **Chiều sâu nguyên tác *Steins;Gate 0*:**
  - **Ống Nixie Divergence gắn luồng việc thực tế:** tự lệch sang nhánh Beta (`1.130205` / `1.130426`) khi gặp lỗi, chuyển `1.048599` lúc phân tích sâu và hội tụ về **Steins Gate (`1.048596`)** khi build/fix thành công kèm hiệu ứng lật số ống Nixie.
  - **Lõi Ký ức Salieri (`memoryProfile`):** ghi nhận số ngày đồng hành, lỗi đã gỡ, Build OK, Thinking Insights và phiên Pomodoro trong ngăn Telemetry & file xuất log — và xóa sạch thực sự về `0` khi nhập mã `Der Alte würfelt nicht`.
  - **Chống lặp LRU-6 & Quiet Focus (`[Q]`):** mở rộng lịch sử chống lặp giọng lên `6` clip, bổ sung chế độ Tập trung yên tĩnh chỉ phát thoại ở các mốc quan trọng trong khi vẫn giữ đầy đủ biểu cảm và phụ đề.
- **Đa ngôn ngữ phụ đề & Bảng phím tắt (`?`):** Bổ sung đầy đủ `44/44` câu phụ đề tiếng Anh (`VOICE_LINES_EN`), nút chuyển nhanh `JP+VI / JP+EN / Chỉ JP` và bảng tra cứu phím tắt nhanh khi nhấn `?`.
- **Kiểm thử hồi quy hình ảnh & CI:** Thêm `scripts/visual_test.py` (chụp `9` kịch bản Chrome `@2x` ở cả `380px` & `520px` + kiểm chứng JS trực tiếp `0` lỗi) và `.github/workflows/verify.yml` chạy tự động trên Python `3.9` & `3.12`.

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
