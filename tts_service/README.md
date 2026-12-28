# Amadeus Kurisu Dynamic TTS Service

Dịch vụ HTTP gọn nhẹ (`http://127.0.0.1:8765/tts`) giúp **Amadeus Makise Kurisu** đọc được mọi câu tiếng Nhật (và sẵn sàng mở rộng tiếng Việt/Anh/Trung) bằng model [starrydark/Makise_Kurisu_Qwen3_TTS](https://huggingface.co/starrydark/Makise_Kurisu_Qwen3_TTS) (`Qwen3-TTS-12Hz-1.7B`).

## Chạy nhanh (không cần cài PyTorch, 0 tốn VRAM)

Chế độ mặc định `hf_space` gọi trực tiếp Hugging Face Space chính thức qua Python chuẩn (không cần `pip install`) kèm bộ đệm ổ đĩa LRU (`200` câu gần nhất):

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

## Chuyển sang chạy Local CUDA hoặc Colab/Remote GPU (tùy chọn)
- **Colab / Kaggle GPU miễn phí:**
  ```powershell
  .\tts_service\start-tts.ps1 -Backend custom_http -RemoteUrl "https://<your-tunnel>/tts"
  ```
- **Local GPU (cần `pip install torch qwen-tts soundfile`):**
  ```powershell
  .\tts_service\start-tts.ps1 -Backend local
  ```

> Khi `tts_service` chưa bật hoặc quá thời gian chờ, plugin Amadeus sẽ **tự động fallback** về 44 clip tiếng Nhật tích hợp sẵn mà không bao giờ báo lỗi.
