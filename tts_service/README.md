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

## 4 chế độ giọng hỗ trợ sẵn
- `kurisu` — Giọng studio chuẩn, rõ nét (mặc định).
- `amadeus` — Giọng thiết bị Amadeus trong game *Steins;Gate 0*.
- `amadeus_anime` — Giọng thiết bị Amadeus trong anime.
- `phone` — Giọng điện thoại (tự động dùng khi **Incoming Call / Auto-Call**).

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
