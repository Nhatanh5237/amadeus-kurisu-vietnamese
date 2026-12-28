"""Pluggable Makise Kurisu Qwen3-TTS backends (zero-dependency HF Space, Remote HTTP, Local CUDA)."""

from __future__ import annotations

import gc
import io
import json
import os
import pathlib
import re
import struct
import threading
import urllib.error
import urllib.parse
import urllib.request
import wave

VALID_SPEAKERS = ("kurisu", "amadeus", "phone")
DEFAULT_SPACE_URL = "https://starrydark-kurisu-qwen3-tts.hf.space"
MAX_TEXT_CHARACTERS = 200
MAX_AUDIO_BYTES = 650 * 1024  # Safe headroom below Antigravity's 1 MiB MCP CallToolResult cap

# Exact text normalization used by starryark/makise-kurisu-tts (space/app.py)
_JA_CHAR = r"[\u3000-\u303f\u3040-\u30ff\u4e00-\u9fff\uff00-\uffef…―〜]"
_VI_CHAR = re.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", re.IGNORECASE)
_SPACE_NEAR_JA = re.compile(rf"(?<={_JA_CHAR})[ \u3000]+|[ \u3000]+(?={_JA_CHAR})")
_TAG_SPACE = re.compile(r"\s*(\[[a-z_]+\])\s*")


def normalize_tts_text(text: str) -> str:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("TTS text cannot be empty.")
    cleaned = _SPACE_NEAR_JA.sub("", text.strip())
    cleaned = _TAG_SPACE.sub(r"\1", cleaned)
    if len(cleaned) > MAX_TEXT_CHARACTERS:
        # Trim cleanly at sentence punctuation if possible
        cut = cleaned[:MAX_TEXT_CHARACTERS]
        for sep in ("。", "！", "？", "!", "?", "、", ","):
            idx = cut.rfind(sep)
            if idx >= MAX_TEXT_CHARACTERS // 2:
                cut = cut[: idx + 1]
                break
        cleaned = cut
    return cleaned


def normalize_speaker(speaker: str | None) -> str:
    s = str(speaker or "kurisu").strip().lower()
    return s if s in VALID_SPEAKERS else "kurisu"


def detect_audio_mime(raw_bytes: bytes, fallback_mime: str = "audio/wav") -> str:
    if raw_bytes.startswith(b"RIFF"):
        return "audio/wav"
    if raw_bytes.startswith(b"OggS"):
        return "audio/ogg"
    if raw_bytes.startswith(b"ID3") or raw_bytes[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
        return "audio/mpeg"
    if len(raw_bytes) >= 12 and raw_bytes[4:8] == b"ftyp":
        return "audio/mp4"
    clean = (fallback_mime or "").split(";")[0].strip().lower()
    if clean.startswith("audio/"):
        return clean
    return "audio/wav"


def shrink_wav_if_needed(raw_bytes: bytes, mime: str) -> tuple[bytes, str]:
    """Ensure WAV payload fits comfortably inside MCP App base64 transport (< 650 KB raw)."""
    mime = detect_audio_mime(raw_bytes, mime)
    if mime != "audio/wav" or len(raw_bytes) <= MAX_AUDIO_BYTES:
        return raw_bytes, mime
    try:
        with wave.open(io.BytesIO(raw_bytes), "rb") as r:
            nch = r.getnchannels()
            sw = r.getsampwidth()
            sr = r.getframerate()
            frames = r.readframes(r.getnframes())
        if sw != 2:
            return raw_bytes, mime
        total_samples = len(frames) // 2
        samples = struct.unpack(f"<{total_samples}h", frames)
        if nch > 1:
            mono = [samples[i] for i in range(0, total_samples, nch)]
        else:
            mono = list(samples)
        # Decimate by 2x if sample rate >= 20kHz (e.g. 24kHz -> 12kHz) to halve size cleanly
        if sr >= 20000:
            mono = mono[::2]
            sr = sr // 2
        out_buf = io.BytesIO()
        with wave.open(out_buf, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(struct.pack(f"<{len(mono)}h", *mono))
        compact = out_buf.getvalue()
        return compact, "audio/wav"
    except Exception:
        return raw_bytes, mime


class BaseTTSBackend:
    name = "base"

    def synthesize(self, text: str, speaker: str = "kurisu", language: str = "Japanese") -> tuple[bytes, str]:
        raise NotImplementedError


class HfSpaceBackend(BaseTTSBackend):
    """Zero-dependency client for starrydark/Kurisu_Qwen3_TTS Hugging Face Space (Gradio HTTP API)."""

    name = "hf_space"

    def __init__(self, space_url: str | None = None, hf_token: str | None = None, timeout: float = 45.0):
        self.space_url = (space_url or os.environ.get("TTS_SPACE_URL") or DEFAULT_SPACE_URL).rstrip("/")
        self.hf_token = (hf_token or os.environ.get("HF_TOKEN") or "").strip() or None
        self.timeout = timeout

    def _headers(self, content_type: str | None = None) -> dict[str, str]:
        h = {"User-Agent": "Amadeus-Kurisu-TTS-Client/1.0"}
        if content_type:
            h["Content-Type"] = content_type
        if self.hf_token:
            h["Authorization"] = f"Bearer {self.hf_token}"
        return h

    def synthesize(self, text: str, speaker: str = "kurisu", language: str = "Japanese") -> tuple[bytes, str]:
        payload = json.dumps({"data": [text, speaker, language]}, ensure_ascii=False).encode("utf-8")
        call_url = f"{self.space_url}/gradio_api/call/generate_speech"

        req = urllib.request.Request(call_url, data=payload, headers=self._headers("application/json"), method="POST")
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            init_data = json.loads(resp.read().decode("utf-8"))

        event_id = init_data.get("event_id")
        if not event_id:
            raise RuntimeError(f"HF Space did not return event_id: {init_data}")

        sse_url = f"{call_url}/{urllib.parse.quote(str(event_id))}"
        sse_req = urllib.request.Request(sse_url, headers=self._headers(), method="GET")
        cur_event = ""
        audio_url = ""
        err_detail = ""

        with urllib.request.urlopen(sse_req, timeout=self.timeout) as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line:
                    continue
                if line.startswith("event:"):
                    cur_event = line[6:].strip()
                elif line.startswith("data:"):
                    data_str = line[5:].strip()
                    if cur_event == "error":
                        err_detail = data_str
                        break
                    if cur_event == "complete":
                        parsed = json.loads(data_str)
                        if isinstance(parsed, list) and parsed:
                            audio_obj = parsed[0]
                            if isinstance(audio_obj, dict):
                                audio_url = str(audio_obj.get("url") or "")
                                if not audio_url and audio_obj.get("path"):
                                    audio_url = f"{self.space_url}/gradio_api/file={audio_obj['path']}"
                            elif isinstance(audio_obj, str):
                                audio_url = audio_obj
                            if not audio_url and len(parsed) > 1:
                                err_detail = str(parsed[1])
                        break

        if not audio_url:
            hint = ""
            if cur_event == "error" and (not err_detail or err_detail == "null"):
                hint = " (likely HF ZeroGPU anonymous IP quota exceeded — set HF_TOKEN in tts_service/.env or env, or use -Backend local / custom_http)"
            raise RuntimeError(f"HF Space synthesis failed ({cur_event}): {err_detail or 'no audio URL returned'}{hint}")

        dl_req = urllib.request.Request(audio_url, headers=self._headers(), method="GET")
        with urllib.request.urlopen(dl_req, timeout=self.timeout) as resp:
            audio_bytes = resp.read()
            ctype = (resp.headers.get("Content-Type") or "audio/wav").split(";")[0].strip().lower()

        if not audio_bytes:
            raise RuntimeError("HF Space returned empty audio bytes.")
        return shrink_wav_if_needed(audio_bytes, ctype or "audio/wav")


class CustomHttpBackend(BaseTTSBackend):
    """Forward synthesis to a remote GPU server (e.g. Google Colab / Kaggle T4 tunnel or future Vietnamese TTS)."""

    name = "custom_http"

    def __init__(self, remote_url: str | None = None, timeout: float = 30.0):
        self.remote_url = (remote_url or os.environ.get("TTS_REMOTE_URL") or "").strip()
        if not self.remote_url:
            raise RuntimeError("TTS_REMOTE_URL must be set when TTS_BACKEND=custom_http.")
        self.timeout = timeout

    def synthesize(self, text: str, speaker: str = "kurisu", language: str = "Japanese") -> tuple[bytes, str]:
        payload = json.dumps({"text": text, "speaker": speaker, "language": language}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            self.remote_url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "Amadeus-Kurisu-TTS-Client/1.0"},
            method="POST",
        )
        opener = (
            urllib.request.build_opener(urllib.request.ProxyHandler({}))
            if any(h in self.remote_url for h in ("127.0.0.1", "localhost", "[::1]"))
            else urllib.request.build_opener()
        )
        with opener.open(req, timeout=self.timeout) as resp:
            audio_bytes = resp.read()
            ctype = (resp.headers.get("Content-Type") or "audio/wav").split(";")[0].strip().lower()
        return shrink_wav_if_needed(audio_bytes, ctype or "audio/wav")


class LocalQwen3Backend(BaseTTSBackend):
    """Local PyTorch Qwen3-TTS backend with automatic 4-bit NF4 quantization for 4-6GB GPUs (e.g. GTX 1650)."""

    name = "local"

    def __init__(self, model_id: str | None = None):
        env_model = (model_id or os.environ.get("TTS_MODEL_ID") or "").strip()
        if not env_model and pathlib.Path(r"E:\amadeus-tts\model").is_dir():
            env_model = r"E:\amadeus-tts\model"
        self.model_id = env_model or "starrydark/Makise_Kurisu_Qwen3_TTS"
        self._model = None
        self._load_lock = threading.Lock()
        self._gpu_lock = threading.Lock()
        self._vieneu = None
        self._vieneu_lock = threading.Lock()
        self._vieneu_ref_audio = (
            os.environ.get("TTS_VI_REF_AUDIO", "").strip()
            or (r"E:\amadeus-tts\vi_ref\kurisu_ref.wav" if pathlib.Path(r"E:\amadeus-tts\vi_ref\kurisu_ref.wav").is_file() else "")
        )
        self._rvc = None
        self._rvc_model_pth, self._rvc_index_path = self._discover_rvc_model()
        self._rvc_contentvec = (
            os.environ.get("TTS_RVC_CONTENTVEC", "").strip()
            or (r"E:\amadeus-tts\rvc\assets\contentvec" if pathlib.Path(r"E:\amadeus-tts\rvc\assets\contentvec").is_dir() else "")
        )
        self._rvc_rmvpe = (
            os.environ.get("TTS_RVC_RMVPE", "").strip()
            or (r"E:\amadeus-tts\rvc\assets\rmvpe.pt" if pathlib.Path(r"E:\amadeus-tts\rvc\assets\rmvpe.pt").is_file() else "")
        )
        self._rvc_base_voice = os.environ.get("TTS_VI_RVC_BASE_VOICE", "Quỳnh Anh").strip() or "Quỳnh Anh"
        self._rvc_f0_up_key = float(os.environ.get("TTS_RVC_F0_UP_KEY", "1.5"))
        self._rvc_index_rate = float(os.environ.get("TTS_RVC_INDEX_RATE", "0.45"))
        self._rvc_protect = float(os.environ.get("TTS_RVC_PROTECT", "0.40"))
        self._rvc_rms_mix = float(os.environ.get("TTS_RVC_RMS_MIX", "0.10"))
        self._synthesizing = False
        self.quant_mode = "unloaded"
        self.last_unload_reason = ""

    @staticmethod
    def _discover_rvc_model() -> tuple[str, str]:
        env_pth = os.environ.get("TTS_RVC_MODEL", "").strip()
        env_idx = os.environ.get("TTS_RVC_INDEX", "").strip()
        if env_pth and pathlib.Path(env_pth).is_file():
            return env_pth, env_idx if (env_idx and pathlib.Path(env_idx).is_file()) else ""
        candidates = (
            (
                r"E:\amadeus-tts\rvc\kurisu_v280\Makise_Kurisu_e280_s36680.pth",
                r"E:\amadeus-tts\rvc\kurisu_v280\added_IVF1349_Flat_nprobe_1_Makise_Kurisu_v2.index",
            ),
            (
                r"E:\amadeus-tts\rvc\kurisu_alt\kurisu0.pth",
                r"E:\amadeus-tts\rvc\kurisu_alt\kurisu0.index",
            ),
        )
        for pth, idx in candidates:
            if pathlib.Path(pth).is_file():
                return pth, idx if pathlib.Path(idx).is_file() else ""
        return "", ""

    @property
    def has_rvc(self) -> bool:
        return bool(
            self._rvc_model_pth
            and self._rvc_contentvec
            and self._rvc_rmvpe
            and pathlib.Path(self._rvc_model_pth).is_file()
            and pathlib.Path(self._rvc_contentvec).is_dir()
            and pathlib.Path(self._rvc_rmvpe).is_file()
        )

    @property
    def rvc_loaded(self) -> bool:
        return bool(self._rvc is not None and self._rvc.is_loaded)

    @property
    def vi_mode(self) -> str:
        return "vieneu_rvc_kurisu" if self.has_rvc else "vieneu_only"

    @property
    def is_loaded(self) -> bool:
        return self._model is not None or self.rvc_loaded or self._vieneu is not None

    @property
    def is_busy(self) -> bool:
        return self._synthesizing

    def _release_cuda_cache(self) -> None:
        gc.collect()
        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.synchronize()
                torch.cuda.empty_cache()
                if hasattr(torch.cuda, "ipc_collect"):
                    torch.cuda.ipc_collect()
        except Exception:
            pass

    def _unload_rvc_locked(self, reason: str = "manual") -> bool:
        if self._rvc is None:
            return False
        unloaded = self._rvc.unload()
        self._rvc = None
        if unloaded:
            print(f"[Amadeus TTS] Unloaded RVC Kurisu from VRAM (reason={reason})", flush=True)
        return unloaded

    def _unload_qwen_locked(self, reason: str = "manual") -> bool:
        if self._model is None:
            return False
        model_ref = self._model
        self._model = None
        self.quant_mode = "unloaded"
        del model_ref
        self._release_cuda_cache()
        print(f"[Amadeus TTS] Unloaded Qwen3-TTS from VRAM (reason={reason})", flush=True)
        return True

    def unload(self, reason: str = "manual") -> bool:
        """Release model weights (Qwen3-TTS, RVC Kurisu, VieNeu-TTS) and CUDA cache safely when idle."""
        unloaded_any = False
        with self._vieneu_lock:
            if self._vieneu is not None:
                self._vieneu = None
                unloaded_any = True
        with self._load_lock:
            with self._gpu_lock:
                self.last_unload_reason = reason
                if self._unload_rvc_locked(reason=reason):
                    unloaded_any = True
                if self._unload_qwen_locked(reason=reason):
                    unloaded_any = True
                else:
                    self.quant_mode = "unloaded"
                if unloaded_any:
                    self._release_cuda_cache()
                return unloaded_any

    @staticmethod
    def _quantize_linear_4bit(mod) -> int:
        import bitsandbytes as bnb
        import torch

        count = 0
        for name, child in list(mod.named_children()):
            if isinstance(child, torch.nn.Linear):
                q = bnb.nn.Linear4bit(
                    child.in_features,
                    child.out_features,
                    bias=child.bias is not None,
                    compute_dtype=torch.float16,
                    compress_statistics=True,
                    quant_type="nf4",
                )
                q.weight = bnb.nn.Params4bit(
                    child.weight.data,
                    requires_grad=False,
                    compress_statistics=True,
                    quant_type="nf4",
                )
                if child.bias is not None:
                    q.bias = torch.nn.Parameter(child.bias.data.to(torch.float16), requires_grad=False)
                setattr(mod, name, q)
                count += 1
            else:
                count += LocalQwen3Backend._quantize_linear_4bit(child)
        return count

    def _ensure_loaded(self):
        if self._model is not None:
            return
        with self._load_lock:
            if self._model is not None:
                return
            import torch
            from qwen_tts import Qwen3TTSModel

            # Free RVC (~510 MiB) before staging Qwen3-TTS 4-bit (~2.2 GB) on 4 GB GPUs
            with self._gpu_lock:
                self._unload_rvc_locked(reason="swap_to_qwen")

            use_cuda = torch.cuda.is_available()
            if not use_cuda:
                self._model = Qwen3TTSModel.from_pretrained(self.model_id, device_map="cpu", dtype=torch.float32)
                self.quant_mode = "cpu_fp32"
                return

            props = torch.cuda.get_device_properties(0)
            vram_gb = props.total_memory / (1024 ** 3)
            major, _ = torch.cuda.get_device_capability(0)
            force_4bit = os.environ.get("TTS_FORCE_4BIT", "").strip().lower() in ("1", "true", "yes")
            disable_4bit = os.environ.get("TTS_DISABLE_4BIT", "").strip().lower() in ("1", "true", "yes")

            if (force_4bit or vram_gb <= 6.5) and not disable_4bit:
                try:
                    m = Qwen3TTSModel.from_pretrained(
                        self.model_id,
                        device_map="cpu",
                        dtype=torch.float16,
                        attn_implementation="sdpa",
                    )
                    self._quantize_linear_4bit(m.model.talker.model.layers)
                    m.model.to("cuda:0")
                    if hasattr(m.model, "speech_tokenizer") and m.model.speech_tokenizer is not None:
                        m.model.speech_tokenizer.model.to("cuda:0")
                        m.model.speech_tokenizer.device = torch.device("cuda:0")
                    m.device = torch.device("cuda:0")
                    self._model = m
                    self.quant_mode = "cuda_4bit_nf4"
                    gc.collect()
                    torch.cuda.empty_cache()
                    return
                except Exception:
                    torch.cuda.empty_cache()

            dtype = torch.bfloat16 if major >= 8 else torch.float16
            self._model = Qwen3TTSModel.from_pretrained(
                self.model_id,
                device_map="cuda:0",
                dtype=dtype,
                attn_implementation="sdpa",
            )
            self.quant_mode = "cuda_bf16" if major >= 8 else "cuda_fp16"

    def warmup(self) -> None:
        try:
            self._ensure_loaded()
            print(f"[Amadeus TTS] Local model ready ({self.quant_mode}) from {self.model_id}", flush=True)
        except Exception as exc:
            print(f"[Amadeus TTS] Local warmup failed: {exc}", flush=True)

    def _ensure_vieneu_loaded(self):
        if self._vieneu is not None:
            return
        with self._vieneu_lock:
            if self._vieneu is not None:
                return
            from vieneu import Vieneu

            self._vieneu = Vieneu(mode="v3turbo", device="cpu", backend="onnx", precision="fp32")
            print("[Amadeus TTS] VieNeu-TTS v3 Turbo ONNX (CPU · 0 MB VRAM) ready for Vietnamese", flush=True)

    def _ensure_rvc_loaded(self):
        if self._rvc is not None and self._rvc.is_loaded:
            return
        if not self.has_rvc:
            return
        with self._load_lock:
            if self._rvc is not None and self._rvc.is_loaded:
                return
            # On 4 GB GPUs (GTX 1650), free Qwen3-TTS if available VRAM < 1300 MiB before loading fp32 RVC
            try:
                import torch

                if torch.cuda.is_available() and self._model is not None:
                    free_b, _ = torch.cuda.mem_get_info()
                    if free_b < 1300 * 1024 * 1024:
                        with self._gpu_lock:
                            self._unload_qwen_locked(reason="swap_to_rvc")
            except Exception:
                pass
            from rvc_engine import RVCConverter

            with self._gpu_lock:
                if self._rvc is None:
                    self._rvc = RVCConverter(
                        model_pth=self._rvc_model_pth,
                        index_path=self._rvc_index_path,
                        contentvec_dir=self._rvc_contentvec,
                        rmvpe_path=self._rvc_rmvpe,
                        device="auto",
                    )
                self._rvc._ensure_loaded()
            print(
                f"[Amadeus TTS] RVC v2 Kurisu ready ({pathlib.Path(self._rvc_model_pth).name}, "
                f"device={self._rvc.device}, faiss={self._rvc.faiss_index is not None})",
                flush=True,
            )

    def _synthesize_vietnamese(self, text: str, speaker: str = "kurisu") -> tuple[bytes, str]:
        import numpy as np
        import soundfile as sf

        self._ensure_vieneu_loaded()
        spk = normalize_speaker(speaker)
        ref_path = pathlib.Path(self._vieneu_ref_audio) if self._vieneu_ref_audio else None
        use_rvc = (spk == "kurisu") and self.has_rvc

        # Stage 1: VieNeu-TTS v3 Turbo ONNX (CPU, crystal-clear 6-tone Vietnamese)
        with self._vieneu_lock:
            self._synthesizing = True
            try:
                if use_rvc:
                    # Expressive natural Vietnamese voice (Quỳnh Anh, ~239 Hz) gives warm human prosody for RVC Kurisu
                    wav = self._vieneu.infer(text=text, voice=self._rvc_base_voice)
                elif spk == "kurisu" and ref_path is not None and ref_path.is_file():
                    wav = self._vieneu.infer(text=text, ref_audio=str(ref_path), denoise=False)
                elif spk == "phone":
                    wav = self._vieneu.infer(text=text, voice="Thùy Dung")
                else:
                    # 'amadeus' or fallback when ref_audio absent -> natural Northern female Vietnamese voice
                    wav = self._vieneu.infer(text=text, voice="Trúc Ly")
                sr = int(getattr(self._vieneu, "sample_rate", 48000))
            finally:
                self._synthesizing = False

        arr = np.asarray(wav, dtype=np.float32)
        if arr.ndim > 1:
            arr = arr.mean(axis=1)

        # Stage 2: RVC v2 Makise Kurisu Voice Conversion (ContentVec + RMVPE + HiFi-GAN NSF + FAISS)
        if use_rvc:
            try:
                self._ensure_rvc_loaded()
                with self._gpu_lock:
                    self._synthesizing = True
                    try:
                        if self._rvc is not None and self._rvc.is_loaded:
                            arr, sr = self._rvc.convert(
                                arr,
                                sr,
                                f0_up_key=self._rvc_f0_up_key,
                                index_rate=self._rvc_index_rate,
                                protect=self._rvc_protect,
                                rms_mix_rate=self._rvc_rms_mix,
                            )
                    finally:
                        self._synthesizing = False
            except Exception as exc:
                print(f"[Amadeus TTS] RVC conversion fallback to VieNeu: {exc}", flush=True)

        # Resample 48/40 kHz -> 24 kHz cleanly so WAV fits comfortably under the 650 KB MCP transport cap
        if sr > 24000:
            try:
                import soxr

                arr = soxr.resample(arr, sr, 24000).astype(np.float32)
                sr = 24000
            except Exception:
                arr = arr[::2]
                sr = sr // 2
        buf = io.BytesIO()
        sf.write(buf, arr, sr, format="WAV", subtype="PCM_16")
        return shrink_wav_if_needed(buf.getvalue(), "audio/wav")

    def synthesize(self, text: str, speaker: str = "kurisu", language: str = "Japanese") -> tuple[bytes, str]:
        import soundfile as sf

        lang = language
        if lang == "Auto":
            if _VI_CHAR.search(text):
                lang = "Vietnamese"
            elif re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", text):
                lang = "Japanese"
            else:
                lang = "English"

        if lang == "Vietnamese":
            return self._synthesize_vietnamese(text=text, speaker=speaker)

        self._ensure_loaded()
        max_new_tokens = min(512, 64 + 4 * len(text))
        with self._gpu_lock:
            self._synthesizing = True
            try:
                wavs, sr = self._model.generate_custom_voice(
                    text=text,
                    speaker=speaker,
                    language=lang,
                    non_streaming_mode=True,
                    max_new_tokens=max_new_tokens,
                )
            finally:
                self._synthesizing = False
        buf = io.BytesIO()
        sf.write(buf, wavs[0], sr, format="WAV", subtype="PCM_16")
        return shrink_wav_if_needed(buf.getvalue(), "audio/wav")


def create_backend(name: str | None = None) -> BaseTTSBackend:
    choice = (name or os.environ.get("TTS_BACKEND") or "hf_space").strip().lower()
    if choice == "hf_space":
        return HfSpaceBackend()
    if choice == "custom_http":
        return CustomHttpBackend()
    if choice == "local":
        return LocalQwen3Backend()
    raise ValueError(f"Unsupported TTS_BACKEND: {choice!r} (choose hf_space, custom_http, or local)")
