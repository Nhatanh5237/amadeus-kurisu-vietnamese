# Amadeus Kurisu Dynamic TTS Service

Dịch vụ HTTP gọn nhẹ (`http://127.0.0.1:8765/tts`) giúp **Amadeus Makise Kurisu** đọc được mọi câu tiếng Nhật (và sẵn sàng mở rộng tiếng Việt/Anh/Trung) bằng model [starrydark/Makise_Kurisu_Qwen3_TTS](https://huggingface.co/starrydark/Makise_Kurisu_Qwen3_TTS) (`Qwen3-TTS-12Hz-1.7B`).

## Chạy tự động (mặc định — 0 thao tác hàng ngày)

Khi **Amadeus MCP Server** khởi động cùng Antigravity (và nút **`TTS: ON`** đang bật), `bin/amadeus-mcp-server.py` sẽ **tự động khởi chạy ngầm `tts_service/server.py`** trên cổng `127.0.0.1:8765` (không hiện cửa sổ terminal):
- Nếu phát hiện môi trường cục bộ tại **`E:\amadeus-tts\env\python.exe`** + **`E:\amadeus-tts\model`**, tự động chạy **`--backend local`** (tự lượng tử hóa **4-bit NF4**, chỉ dùng ~`2.1 GB` VRAM trên GTX 1650, **100% offline, 0 quota vĩnh viễn**).
- Nếu chưa cài Local, tự động dùng **`--backend hf_space`** (0 VRAM, không cần PyTorch).

Nếu muốn chạy thủ công hoặc đổi backend (tùy chọn):
```powershell
.\tts_service\start-tts.ps1
```

Kiểm tra trạng thái:
```powershell
Invoke-RestMethod http://127.0.0.1:8765/health
```

## 3 chế độ giọng & ngôn ngữ trong checkpoint v3
- **Giọng (`speaker`):**
  - `kurisu` — Giọng studio chuẩn, rõ nét (mặc định).
  - `amadeus` — Giọng thiết bị Amadeus trong *Steins;Gate 0*.
  - `phone` — Giọng điện thoại (tự động dùng khi **Incoming Call / Auto-Call**).
- **Ngôn ngữ (`language`):**
  - `Japanese` (mặc định, CER `0.030`)
  - `English` (chuyển ngay trong ngăn **Log (`L`)** → **`Ngôn ngữ: JP / EN`**, WER `0.002`)

## Cấp Hugging Face Token (khuyên dùng nếu dùng VPN/WARP hoặc hết ZeroGPU quota)
Tạo token miễn phí (quyền **Read**) tại https://huggingface.co/settings/tokens rồi lưu vào tệp `tts_service/.env` (đã có trong `.gitignore`, không bị commit lên Git):
```env
HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxx
```

## Tùy chọn nâng cao (Local CUDA hoặc Remote HTTP)
- **Local GPU (100% offline, cần `pip install torch qwen-tts soundfile`):**
  ```powershell
  .\tts_service\start-tts.ps1 -Backend local
  ```
- **Remote HTTP tùy chỉnh:**
  ```powershell
  .\tts_service\start-tts.ps1 -Backend custom_http -RemoteUrl "https://<your-endpoint>/tts"
  ```

> Khi `tts_service` chưa bật hoặc quá thời gian chờ, plugin Amadeus sẽ **tự động fallback** về 44 clip tiếng Nhật tích hợp sẵn mà không bao giờ báo lỗi.
