"""Zero-fairseq, PyTorch 2.6 native RVC v2 inference engine (ContentVec + RMVPE + HiFi-GAN NSF + FAISS)."""

from __future__ import annotations

import gc
import math
import os
import pathlib
import threading
from typing import Optional

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.nn.utils import remove_weight_norm, weight_norm


# ---------------------------------------------------------------------------
# 1. Official RMVPE Pitch Extractor (exact 741-key E2E architecture)
# ---------------------------------------------------------------------------

class _ConvBlockRes(nn.Module):
    def __init__(self, in_channels: int, out_channels: int, momentum: float = 0.01):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, (3, 3), (1, 1), (1, 1), bias=False),
            nn.BatchNorm2d(out_channels, momentum=momentum),
            nn.ReLU(),
            nn.Conv2d(out_channels, out_channels, (3, 3), (1, 1), (1, 1), bias=False),
            nn.BatchNorm2d(out_channels, momentum=momentum),
            nn.ReLU(),
        )
        if in_channels != out_channels:
            self.shortcut = nn.Conv2d(in_channels, out_channels, (1, 1))
            self.is_shortcut = True
        else:
            self.is_shortcut = False

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.is_shortcut:
            return self.conv(x) + self.shortcut(x)
        return self.conv(x) + x


class _ResEncoderBlock(nn.Module):
    def __init__(self, in_c: int, out_c: int, kernel_size, n_blocks: int = 1, momentum: float = 0.01):
        super().__init__()
        self.n_blocks = n_blocks
        self.kernel_size = kernel_size
        self.conv = nn.ModuleList()
        self.conv.append(_ConvBlockRes(in_c, out_c, momentum))
        for _ in range(n_blocks - 1):
            self.conv.append(_ConvBlockRes(out_c, out_c, momentum))
        if kernel_size is not None:
            self.pool = nn.AvgPool2d(kernel_size=kernel_size)

    def forward(self, x: torch.Tensor):
        for blk in self.conv:
            x = blk(x)
        if self.kernel_size is not None:
            return x, self.pool(x)
        return x


class _Encoder(nn.Module):
    def __init__(self, in_c: int, in_size: int, n_encoders: int, kernel_size, n_blocks: int, out_c: int = 16, momentum: float = 0.01):
        super().__init__()
        self.bn = nn.BatchNorm2d(in_c, momentum=momentum)
        self.layers = nn.ModuleList()
        self.latent_channels = []
        for _ in range(n_encoders):
            self.layers.append(_ResEncoderBlock(in_c, out_c, kernel_size, n_blocks, momentum))
            self.latent_channels.append([out_c, in_size])
            in_c = out_c
            out_c *= 2
            in_size //= 2
        self.out_size = in_size
        self.out_channel = out_c

    def forward(self, x: torch.Tensor):
        concat_tensors = []
        x = self.bn(x)
        for layer in self.layers:
            t, x = layer(x)
            concat_tensors.append(t)
        return x, concat_tensors


class _Intermediate(nn.Module):
    def __init__(self, in_c: int, out_c: int, n_inters: int, n_blocks: int, momentum: float = 0.01):
        super().__init__()
        self.layers = nn.ModuleList()
        self.layers.append(_ResEncoderBlock(in_c, out_c, None, n_blocks, momentum))
        for _ in range(n_inters - 1):
            self.layers.append(_ResEncoderBlock(out_c, out_c, None, n_blocks, momentum))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        for layer in self.layers:
            x = layer(x)
        return x


class _ResDecoderBlock(nn.Module):
    def __init__(self, in_c: int, out_c: int, stride, n_blocks: int = 1, momentum: float = 0.01):
        super().__init__()
        out_pad = (0, 1) if stride == (1, 2) else (1, 1)
        self.conv1 = nn.Sequential(
            nn.ConvTranspose2d(in_c, out_c, (3, 3), stride, (1, 1), out_pad, bias=False),
            nn.BatchNorm2d(out_c, momentum=momentum),
            nn.ReLU(),
        )
        self.conv2 = nn.ModuleList()
        self.conv2.append(_ConvBlockRes(out_c * 2, out_c, momentum))
        for _ in range(n_blocks - 1):
            self.conv2.append(_ConvBlockRes(out_c, out_c, momentum))

    def forward(self, x: torch.Tensor, concat_tensor: torch.Tensor) -> torch.Tensor:
        x = self.conv1(x)
        x = torch.cat((x, concat_tensor), dim=1)
        for blk in self.conv2:
            x = blk(x)
        return x


class _Decoder(nn.Module):
    def __init__(self, in_c: int, n_decoders: int, stride, n_blocks: int, momentum: float = 0.01):
        super().__init__()
        self.layers = nn.ModuleList()
        for _ in range(n_decoders):
            out_c = in_c // 2
            self.layers.append(_ResDecoderBlock(in_c, out_c, stride, n_blocks, momentum))
            in_c = out_c

    def forward(self, x: torch.Tensor, concat_tensors: list[torch.Tensor]) -> torch.Tensor:
        for i, layer in enumerate(self.layers):
            x = layer(x, concat_tensors[-1 - i])
        return x


class _DeepUnet(nn.Module):
    def __init__(self, kernel_size, n_blocks: int, en_de_layers: int = 5, inter_layers: int = 4, in_c: int = 1, en_out_c: int = 16):
        super().__init__()
        self.encoder = _Encoder(in_c, 128, en_de_layers, kernel_size, n_blocks, en_out_c)
        self.intermediate = _Intermediate(self.encoder.out_channel // 2, self.encoder.out_channel, inter_layers, n_blocks)
        self.decoder = _Decoder(self.encoder.out_channel, en_de_layers, kernel_size, n_blocks)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x, concat_tensors = self.encoder(x)
        x = self.intermediate(x)
        x = self.decoder(x, concat_tensors)
        return x


class _BiGRU(nn.Module):
    def __init__(self, input_features: int, hidden_features: int, num_layers: int):
        super().__init__()
        self.gru = nn.GRU(input_features, hidden_features, num_layers=num_layers, batch_first=True, bidirectional=True)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.gru(x)[0]


class _RMVPEE2E(nn.Module):
    def __init__(self, n_blocks: int = 4, n_gru: int = 1, kernel_size=(2, 2), en_de_layers: int = 5, inter_layers: int = 4, in_c: int = 1, en_out_c: int = 16):
        super().__init__()
        self.unet = _DeepUnet(kernel_size, n_blocks, en_de_layers, inter_layers, in_c, en_out_c)
        self.cnn = nn.Conv2d(en_out_c, 3, (3, 3), padding=(1, 1))
        self.fc = nn.Sequential(
            _BiGRU(3 * 128, 256, n_gru),
            nn.Linear(512, 360),
            nn.Dropout(0.25),
            nn.Sigmoid(),
        )

    def forward(self, mel: torch.Tensor) -> torch.Tensor:
        mel = mel.transpose(-1, -2).unsqueeze(1)
        x = self.cnn(self.unet(mel)).transpose(1, 2).flatten(-2)
        return self.fc(x)


class RMVPEExtractor:
    """Fast RMVPE F0 extractor matching official RVC Mel + 360-bin pitch decoding."""

    def __init__(self, model_path: str, device: torch.device, is_half: bool = True):
        self.device = device
        self.is_half = is_half and device.type == "cuda"
        model = _RMVPEE2E(4, 1, (2, 2))
        ckpt = torch.load(model_path, map_location="cpu", weights_only=False)
        model.load_state_dict(ckpt, strict=True)
        model.eval()
        if self.is_half:
            model = model.half()
        self.model = model.to(device)

        from librosa.filters import mel as librosa_mel

        mel_basis = librosa_mel(sr=16000, n_fft=1024, n_mels=128, fmin=30, fmax=8000, htk=True)
        self.mel_basis = torch.from_numpy(mel_basis).float().to(device)
        self.hann_window = torch.hann_window(1024, device=device)
        cents = 20 * np.arange(360) + 1997.3794084376191
        self.cents_mapping = np.pad(cents, (4, 4))

    @torch.inference_mode()
    def infer_from_audio(self, audio_16k: np.ndarray, thred: float = 0.03) -> np.ndarray:
        audio = torch.from_numpy(audio_16k).float().to(self.device).unsqueeze(0)
        fft = torch.stft(
            audio,
            n_fft=1024,
            hop_length=160,
            win_length=1024,
            window=self.hann_window,
            center=True,
            return_complex=True,
        )
        mag = torch.sqrt(torch.clamp(fft.real ** 2 + fft.imag ** 2, min=1e-10))
        mel = torch.matmul(self.mel_basis, mag)
        mel = torch.log(torch.clamp(mel, min=1e-5))

        n_frames = mel.shape[-1]
        n_pad = 32 * ((n_frames - 1) // 32 + 1) - n_frames
        if n_pad > 0:
            mel = F.pad(mel, (0, n_pad), mode="constant")
        mel_in = mel.half() if self.is_half else mel
        hidden = self.model(mel_in).float().squeeze(0)[:n_frames].cpu().numpy()

        center = np.argmax(hidden, axis=1)
        salience = np.pad(hidden, ((0, 0), (4, 4)))
        starts = center
        ends = center + 9
        idx = np.arange(salience.shape[0])[:, None]
        cols = starts[:, None] + np.arange(9)[None, :]
        local_sal = salience[idx, cols]
        local_cents = self.cents_mapping[cols]
        product_sum = np.sum(local_sal * local_cents, axis=1)
        weight_sum = np.sum(local_sal, axis=1)
        cents = product_sum / np.maximum(weight_sum, 1e-9)
        max_val = np.max(hidden, axis=1)
        cents[max_val <= thred] = 0.0
        f0 = 10.0 * (2.0 ** (cents / 1200.0))
        f0[cents == 0.0] = 0.0
        return f0.astype(np.float64)


# ---------------------------------------------------------------------------
# 2. Official RVC v2 SynthesizerTrnMs768NSFsid (exact 457-key inference graph)
# ---------------------------------------------------------------------------

def _sequence_mask(length: torch.Tensor, max_length: Optional[int] = None) -> torch.Tensor:
    if max_length is None:
        max_length = int(length.max().item())
    x = torch.arange(max_length, dtype=length.dtype, device=length.device)
    return x.unsqueeze(0) < length.unsqueeze(1)


def _get_padding(kernel_size: int, dilation: int = 1) -> int:
    return int((kernel_size * dilation - dilation) / 2)


def _fused_add_tanh_sigmoid_multiply(input_a: torch.Tensor, input_b: torch.Tensor, n_channels: int) -> torch.Tensor:
    in_act = input_a + input_b
    t_act = torch.tanh(in_act[:, :n_channels, :])
    s_act = torch.sigmoid(in_act[:, n_channels:, :])
    return t_act * s_act


class _LayerNorm(nn.Module):
    def __init__(self, channels: int, eps: float = 1e-5):
        super().__init__()
        self.channels = channels
        self.eps = eps
        self.gamma = nn.Parameter(torch.ones(channels))
        self.beta = nn.Parameter(torch.zeros(channels))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x.transpose(1, -1)
        x = F.layer_norm(x, (self.channels,), self.gamma, self.beta, self.eps)
        return x.transpose(1, -1)


class _MultiHeadAttention(nn.Module):
    def __init__(self, channels: int, out_channels: int, n_heads: int, p_dropout: float = 0.0, window_size: Optional[int] = None):
        super().__init__()
        self.channels = channels
        self.out_channels = out_channels
        self.n_heads = n_heads
        self.k_channels = channels // n_heads
        self.window_size = window_size
        self.conv_q = nn.Conv1d(channels, channels, 1)
        self.conv_k = nn.Conv1d(channels, channels, 1)
        self.conv_v = nn.Conv1d(channels, channels, 1)
        self.conv_o = nn.Conv1d(channels, out_channels, 1)
        self.drop = nn.Dropout(p_dropout)
        if window_size is not None:
            rel_stddev = self.k_channels ** -0.5
            self.emb_rel_k = nn.Parameter(torch.randn(1, window_size * 2 + 1, self.k_channels) * rel_stddev)
            self.emb_rel_v = nn.Parameter(torch.randn(1, window_size * 2 + 1, self.k_channels) * rel_stddev)

    def forward(self, x: torch.Tensor, c: torch.Tensor, attn_mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        q = self.conv_q(x)
        k = self.conv_k(c)
        v = self.conv_v(c)
        x_out = self._attention(q, k, v, mask=attn_mask)
        return self.conv_o(x_out)

    def _attention(self, query: torch.Tensor, key: torch.Tensor, value: torch.Tensor, mask=None) -> torch.Tensor:
        b, d, t_s = key.size()
        t_t = query.size(2)
        query = query.view(b, self.n_heads, self.k_channels, t_t).transpose(2, 3)
        key = key.view(b, self.n_heads, self.k_channels, t_s).transpose(2, 3)
        value = value.view(b, self.n_heads, self.k_channels, t_s).transpose(2, 3)
        scores = torch.matmul(query / math.sqrt(self.k_channels), key.transpose(-2, -1))
        if self.window_size is not None:
            key_rel = self._get_relative_embeddings(self.emb_rel_k, t_s)
            rel_logits = torch.matmul(query / math.sqrt(self.k_channels), key_rel.unsqueeze(0).transpose(-2, -1))
            scores = scores + self._relative_position_to_absolute_position(rel_logits)
        if mask is not None:
            scores = scores.masked_fill(mask == 0, -1e4)
        p_attn = self.drop(F.softmax(scores, dim=-1))
        output = torch.matmul(p_attn, value)
        if self.window_size is not None:
            rel_weights = self._absolute_position_to_relative_position(p_attn)
            val_rel = self._get_relative_embeddings(self.emb_rel_v, t_s)
            output = output + torch.matmul(rel_weights, val_rel.unsqueeze(0))
        return output.transpose(2, 3).contiguous().view(b, d, t_t)

    def _get_relative_embeddings(self, rel_emb: torch.Tensor, length: int) -> torch.Tensor:
        pad_len = max(length - (self.window_size + 1), 0)
        start = max((self.window_size + 1) - length, 0)
        end = start + 2 * length - 1
        if pad_len > 0:
            rel_emb = F.pad(rel_emb, (0, 0, pad_len, pad_len, 0, 0))
        return rel_emb[:, start:end]

    @staticmethod
    def _relative_position_to_absolute_position(x: torch.Tensor) -> torch.Tensor:
        b, h, l, _ = x.size()
        x = F.pad(x, (0, 1))
        x_flat = x.view(b, h, l * 2 * l)
        x_flat = F.pad(x_flat, (0, l - 1))
        x_final = x_flat.view(b, h, l + 1, 2 * l - 1)[:, :, :l, l - 1 :]
        return x_final

    @staticmethod
    def _absolute_position_to_relative_position(x: torch.Tensor) -> torch.Tensor:
        b, h, l, _ = x.size()
        x = F.pad(x, (0, l - 1))
        x_flat = x.view(b, h, l * l + l * (l - 1))
        x_flat = F.pad(x_flat, (l, 0))
        return x_flat.view(b, h, l, 2 * l)[:, :, :, 1:]


class _FFN(nn.Module):
    def __init__(self, in_c: int, out_c: int, filter_c: int, kernel_size: int, p_dropout: float = 0.0):
        super().__init__()
        self.kernel_size = kernel_size
        self.conv_1 = nn.Conv1d(in_c, filter_c, kernel_size)
        self.conv_2 = nn.Conv1d(filter_c, out_c, kernel_size)
        self.drop = nn.Dropout(p_dropout)

    def _same_pad(self, x: torch.Tensor) -> torch.Tensor:
        if self.kernel_size == 1:
            return x
        pl = (self.kernel_size - 1) // 2
        pr = self.kernel_size // 2
        return F.pad(x, (pl, pr))

    def forward(self, x: torch.Tensor, x_mask: torch.Tensor) -> torch.Tensor:
        x = self.conv_1(self._same_pad(x * x_mask))
        x = torch.relu(x)
        x = self.drop(x)
        x = self.conv_2(self._same_pad(x * x_mask))
        return x * x_mask


class _TransformerEncoder(nn.Module):
    def __init__(self, hidden_c: int, filter_c: int, n_heads: int, n_layers: int, kernel_size: int = 1, p_dropout: float = 0.0, window_size: int = 10):
        super().__init__()
        self.n_layers = n_layers
        self.drop = nn.Dropout(p_dropout)
        self.attn_layers = nn.ModuleList()
        self.norm_layers_1 = nn.ModuleList()
        self.ffn_layers = nn.ModuleList()
        self.norm_layers_2 = nn.ModuleList()
        for _ in range(n_layers):
            self.attn_layers.append(_MultiHeadAttention(hidden_c, hidden_c, n_heads, p_dropout, window_size))
            self.norm_layers_1.append(_LayerNorm(hidden_c))
            self.ffn_layers.append(_FFN(hidden_c, hidden_c, filter_c, kernel_size, p_dropout))
            self.norm_layers_2.append(_LayerNorm(hidden_c))

    def forward(self, x: torch.Tensor, x_mask: torch.Tensor) -> torch.Tensor:
        attn_mask = x_mask.unsqueeze(2) * x_mask.unsqueeze(-1)
        x = x * x_mask
        for i in range(self.n_layers):
            y = self.drop(self.attn_layers[i](x, x, attn_mask))
            x = self.norm_layers_1[i](x + y)
            y = self.drop(self.ffn_layers[i](x, x_mask))
            x = self.norm_layers_2[i](x + y)
        return x * x_mask


class _TextEncoder768(nn.Module):
    def __init__(self, out_channels: int, hidden_channels: int, filter_channels: int, n_heads: int, n_layers: int, kernel_size: int, p_dropout: float, f0: bool = True):
        super().__init__()
        self.out_channels = out_channels
        self.hidden_channels = hidden_channels
        self.emb_phone = nn.Linear(768, hidden_channels)
        self.lrelu = nn.LeakyReLU(0.1, inplace=True)
        self.emb_pitch = nn.Embedding(256, hidden_channels) if f0 else None
        self.encoder = _TransformerEncoder(hidden_channels, filter_channels, n_heads, n_layers, kernel_size, p_dropout)
        self.proj = nn.Conv1d(hidden_channels, out_channels * 2, 1)

    def forward(self, phone: torch.Tensor, pitch: Optional[torch.Tensor], lengths: torch.Tensor):
        if pitch is None or self.emb_pitch is None:
            x = self.emb_phone(phone) * math.sqrt(self.hidden_channels)
        else:
            x = (self.emb_phone(phone) + self.emb_pitch(pitch)) * math.sqrt(self.hidden_channels)
        x = self.lrelu(x).transpose(1, -1)
        x_mask = _sequence_mask(lengths, x.size(2)).to(x.dtype).unsqueeze(1)
        x = self.encoder(x * x_mask, x_mask)
        stats = self.proj(x) * x_mask
        m, logs = torch.split(stats, self.out_channels, dim=1)
        return m, logs, x_mask


class _WN(nn.Module):
    def __init__(self, hidden_c: int, kernel_size: int, dilation_rate: int, n_layers: int, gin_channels: int = 0):
        super().__init__()
        self.hidden_channels = hidden_c
        self.n_layers = n_layers
        self.in_layers = nn.ModuleList()
        self.res_skip_layers = nn.ModuleList()
        if gin_channels != 0:
            self.cond_layer = weight_norm(nn.Conv1d(gin_channels, 2 * hidden_c * n_layers, 1), name="weight")
        for i in range(n_layers):
            dil = dilation_rate ** i
            pad = int((kernel_size * dil - dil) / 2)
            self.in_layers.append(weight_norm(nn.Conv1d(hidden_c, 2 * hidden_c, kernel_size, dilation=dil, padding=pad), name="weight"))
            res_c = hidden_c if i == n_layers - 1 else 2 * hidden_c
            self.res_skip_layers.append(weight_norm(nn.Conv1d(hidden_c, res_c, 1), name="weight"))

    def forward(self, x: torch.Tensor, x_mask: torch.Tensor, g: Optional[torch.Tensor] = None) -> torch.Tensor:
        output = torch.zeros_like(x)
        g_cond = self.cond_layer(g) if g is not None else None
        for i in range(self.n_layers):
            x_in = self.in_layers[i](x)
            if g_cond is not None:
                c_off = i * 2 * self.hidden_channels
                g_l = g_cond[:, c_off : c_off + 2 * self.hidden_channels, :]
            else:
                g_l = torch.zeros_like(x_in)
            acts = _fused_add_tanh_sigmoid_multiply(x_in, g_l, self.hidden_channels)
            res_skip = self.res_skip_layers[i](acts)
            if i < self.n_layers - 1:
                x = (x + res_skip[:, : self.hidden_channels, :]) * x_mask
                output = output + res_skip[:, self.hidden_channels :, :]
            else:
                output = output + res_skip
        return output * x_mask

    def remove_weight_norm(self) -> None:
        if hasattr(self, "cond_layer"):
            remove_weight_norm(self.cond_layer)
        for l in self.in_layers:
            remove_weight_norm(l)
        for l in self.res_skip_layers:
            remove_weight_norm(l)


class _Flip(nn.Module):
    def forward(self, x: torch.Tensor, *args, reverse: bool = False, **kwargs):
        return torch.flip(x, [1])


class _ResidualCouplingLayer(nn.Module):
    def __init__(self, channels: int, hidden_c: int, kernel_size: int, dilation_rate: int, n_layers: int, gin_channels: int = 0):
        super().__init__()
        self.half_channels = channels // 2
        self.pre = nn.Conv1d(self.half_channels, hidden_c, 1)
        self.enc = _WN(hidden_c, kernel_size, dilation_rate, n_layers, gin_channels=gin_channels)
        self.post = nn.Conv1d(hidden_c, self.half_channels, 1)

    def forward(self, x: torch.Tensor, x_mask: torch.Tensor, g: Optional[torch.Tensor] = None, reverse: bool = False) -> torch.Tensor:
        x0, x1 = torch.split(x, [self.half_channels, self.half_channels], dim=1)
        h = self.pre(x0) * x_mask
        h = self.enc(h, x_mask, g=g)
        m = self.post(h) * x_mask
        x1 = (x1 - m) * x_mask if reverse else (x1 + m) * x_mask
        return torch.cat([x0, x1], dim=1)

    def remove_weight_norm(self) -> None:
        self.enc.remove_weight_norm()


class _ResidualCouplingBlock(nn.Module):
    def __init__(self, channels: int, hidden_c: int, kernel_size: int, dilation_rate: int, n_layers: int, n_flows: int = 4, gin_channels: int = 0):
        super().__init__()
        self.flows = nn.ModuleList()
        for _ in range(n_flows):
            self.flows.append(_ResidualCouplingLayer(channels, hidden_c, kernel_size, dilation_rate, n_layers, gin_channels))
            self.flows.append(_Flip())

    def forward(self, x: torch.Tensor, x_mask: torch.Tensor, g: Optional[torch.Tensor] = None, reverse: bool = False) -> torch.Tensor:
        if not reverse:
            for flow in self.flows:
                x = flow(x, x_mask, g=g, reverse=False)
        else:
            for flow in reversed(self.flows):
                x = flow(x, x_mask, g=g, reverse=True)
        return x

    def remove_weight_norm(self) -> None:
        for i in range(0, len(self.flows), 2):
            self.flows[i].remove_weight_norm()


class _SineGen(nn.Module):
    def __init__(self, samp_rate: int, harmonic_num: int = 0, sine_amp: float = 0.1, noise_std: float = 0.003, voiced_threshold: float = 0.0):
        super().__init__()
        self.sine_amp = sine_amp
        self.noise_std = noise_std
        self.harmonic_num = harmonic_num
        self.dim = harmonic_num + 1
        self.sampling_rate = samp_rate
        self.voiced_threshold = voiced_threshold

    def forward(self, f0: torch.Tensor, upp: int) -> torch.Tensor:
        with torch.no_grad():
            if f0.ndim == 2:
                f0 = f0.unsqueeze(-1)
            fn = f0 * torch.arange(1, self.dim + 1, device=f0.device, dtype=f0.dtype)
            rad = (fn / self.sampling_rate) % 1
            rand_ini = torch.rand(fn.shape[0], fn.shape[2], device=fn.device, dtype=fn.dtype)
            rand_ini[:, 0] = 0
            rad[:, 0, :] = rad[:, 0, :] + rand_ini
            rad_down = F.interpolate(rad.transpose(2, 1), scale_factor=1.0 / upp, mode="linear", align_corners=False).transpose(2, 1)
            phase = torch.cumsum(rad_down, dim=1) * 2 * math.pi
            phase = F.interpolate(phase.transpose(2, 1) * upp, size=f0.shape[1], mode="linear", align_corners=False).transpose(2, 1)
            sines = torch.sin(phase) * self.sine_amp
            uv = (f0 > self.voiced_threshold).to(f0.dtype)
            noise_amp = uv * self.noise_std + (1.0 - uv) * (self.sine_amp / 3.0)
            noise = noise_amp * torch.randn_like(sines)
            return sines * uv + noise


class _SourceModuleHnNSF(nn.Module):
    def __init__(self, sampling_rate: int, harmonic_num: int = 0, sine_amp: float = 0.1, add_noise_std: float = 0.003, voiced_threshod: float = 0.0):
        super().__init__()
        self.l_sin_gen = _SineGen(sampling_rate, harmonic_num, sine_amp, add_noise_std, voiced_threshod)
        self.l_linear = nn.Linear(harmonic_num + 1, 1)
        self.l_tanh = nn.Tanh()

    def forward(self, x: torch.Tensor, upp: int = 1) -> torch.Tensor:
        sine_wavs = self.l_sin_gen(x, upp)
        sine_wavs = sine_wavs.to(dtype=self.l_linear.weight.dtype)
        return self.l_tanh(self.l_linear(sine_wavs))


class _ResBlock1(nn.Module):
    def __init__(self, channels: int, kernel_size: int = 3, dilation=(1, 3, 5)):
        super().__init__()
        self.convs1 = nn.ModuleList([
            weight_norm(nn.Conv1d(channels, channels, kernel_size, 1, dilation=d, padding=_get_padding(kernel_size, d)))
            for d in dilation
        ])
        self.convs2 = nn.ModuleList([
            weight_norm(nn.Conv1d(channels, channels, kernel_size, 1, dilation=1, padding=_get_padding(kernel_size, 1)))
            for _ in dilation
        ])

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        for c1, c2 in zip(self.convs1, self.convs2):
            xt = F.leaky_relu(x, 0.1)
            xt = c1(xt)
            xt = F.leaky_relu(xt, 0.1)
            xt = c2(xt)
            x = xt + x
        return x

    def remove_weight_norm(self) -> None:
        for l in self.convs1:
            remove_weight_norm(l)
        for l in self.convs2:
            remove_weight_norm(l)


class _GeneratorNSF(nn.Module):
    def __init__(
        self,
        initial_channel: int,
        resblock: str,
        resblock_kernel_sizes: list[int],
        resblock_dilation_sizes: list[list[int]],
        upsample_rates: list[int],
        upsample_initial_channel: int,
        upsample_kernel_sizes: list[int],
        gin_channels: int,
        sr: int,
    ):
        super().__init__()
        self.num_kernels = len(resblock_kernel_sizes)
        self.num_upsamples = len(upsample_rates)
        self.upp = int(np.prod(upsample_rates))
        self.f0_upsamp = nn.Upsample(scale_factor=self.upp)
        self.m_source = _SourceModuleHnNSF(sampling_rate=sr, harmonic_num=0)
        self.conv_pre = nn.Conv1d(initial_channel, upsample_initial_channel, 7, 1, padding=3)
        self.ups = nn.ModuleList()
        self.noise_convs = nn.ModuleList()
        for i, (u, k) in enumerate(zip(upsample_rates, upsample_kernel_sizes)):
            c_cur = upsample_initial_channel // (2 ** (i + 1))
            self.ups.append(weight_norm(nn.ConvTranspose1d(upsample_initial_channel // (2 ** i), c_cur, k, u, padding=(k - u) // 2)))
            if i + 1 < len(upsample_rates):
                stride_f0 = int(np.prod(upsample_rates[i + 1 :]))
                self.noise_convs.append(nn.Conv1d(1, c_cur, kernel_size=stride_f0 * 2, stride=stride_f0, padding=stride_f0 // 2))
            else:
                self.noise_convs.append(nn.Conv1d(1, c_cur, kernel_size=1))
        self.resblocks = nn.ModuleList()
        for i in range(len(self.ups)):
            ch = upsample_initial_channel // (2 ** (i + 1))
            for k, d in zip(resblock_kernel_sizes, resblock_dilation_sizes):
                self.resblocks.append(_ResBlock1(ch, k, d))
        self.conv_post = nn.Conv1d(ch, 1, 7, 1, padding=3, bias=False)
        if gin_channels != 0:
            self.cond = nn.Conv1d(gin_channels, upsample_initial_channel, 1)

    def forward(self, x: torch.Tensor, f0: torch.Tensor, g: Optional[torch.Tensor] = None) -> torch.Tensor:
        har_source = self.m_source(self.f0_upsamp(f0[:, None]).transpose(1, 2), self.upp).transpose(1, 2)
        x = self.conv_pre(x)
        if g is not None:
            x = x + self.cond(g)
        for i in range(self.num_upsamples):
            x = F.leaky_relu(x, 0.1)
            x = self.ups[i](x)
            x = x + self.noise_convs[i](har_source)
            xs = None
            for j in range(self.num_kernels):
                rb = self.resblocks[i * self.num_kernels + j](x)
                xs = rb if xs is None else (xs + rb)
            x = xs / self.num_kernels
        x = F.leaky_relu(x)
        x = self.conv_post(x)
        return torch.tanh(x)

    def remove_weight_norm(self) -> None:
        for l in self.ups:
            remove_weight_norm(l)
        for l in self.resblocks:
            l.remove_weight_norm()


class SynthesizerTrnMs768NSFsid(nn.Module):
    """Official RVC v2 F0 synthesizer matching standard .pth checkpoint weights."""

    def __init__(
        self,
        spec_channels,
        segment_size,
        inter_channels,
        hidden_channels,
        filter_channels,
        n_heads,
        n_layers,
        kernel_size,
        p_dropout,
        resblock,
        resblock_kernel_sizes,
        resblock_dilation_sizes,
        upsample_rates,
        upsample_initial_channel,
        upsample_kernel_sizes,
        spk_embed_dim,
        gin_channels,
        sr,
    ):
        super().__init__()
        self.enc_p = _TextEncoder768(inter_channels, hidden_channels, filter_channels, n_heads, n_layers, kernel_size, p_dropout, f0=True)
        self.dec = _GeneratorNSF(
            inter_channels,
            resblock,
            resblock_kernel_sizes,
            resblock_dilation_sizes,
            upsample_rates,
            upsample_initial_channel,
            upsample_kernel_sizes,
            gin_channels=gin_channels,
            sr=sr,
        )
        self.flow = _ResidualCouplingBlock(inter_channels, hidden_channels, 5, 1, 3, gin_channels=gin_channels)
        self.emb_g = nn.Embedding(spk_embed_dim, gin_channels)

    def remove_weight_norm(self) -> None:
        self.dec.remove_weight_norm()
        self.flow.remove_weight_norm()

    @torch.inference_mode()
    def infer(self, phone: torch.Tensor, phone_lengths: torch.Tensor, pitch: torch.Tensor, nsff0: torch.Tensor, sid: torch.Tensor):
        g = self.emb_g(sid).unsqueeze(-1)
        m_p, logs_p, x_mask = self.enc_p(phone, pitch, phone_lengths)
        z_p = (m_p + torch.exp(logs_p) * torch.randn_like(m_p) * 0.66666) * x_mask
        z = self.flow(z_p, x_mask, g=g, reverse=True)
        o = self.dec(z * x_mask, nsff0, g=g)
        return o


# ---------------------------------------------------------------------------
# 3. Complete RVC v2 Voice Conversion Pipeline (ContentVec + RMVPE + FAISS)
# ---------------------------------------------------------------------------

class RVCConverter:
    """High-fidelity RVC v2 converter optimized for 4GB GPUs (GTX 1650) with clean VRAM unload."""

    def __init__(
        self,
        model_pth: str,
        index_path: str = "",
        contentvec_dir: str = r"E:\amadeus-tts\rvc\assets\contentvec",
        rmvpe_path: str = r"E:\amadeus-tts\rvc\assets\rmvpe.pt",
        device: str = "auto",
    ):
        self.model_pth = str(model_pth)
        self.index_path = str(index_path or "")
        self.contentvec_dir = str(contentvec_dir)
        self.rmvpe_path = str(rmvpe_path)
        self.req_device = device
        self._lock = threading.Lock()
        self._loaded = False
        self.device = torch.device("cpu")
        self.is_half = False
        self.tgt_sr = 40000
        self.hubert = None
        self.rmvpe = None
        self.net_g = None
        self.faiss_index = None
        self.big_npy = None

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def _ensure_loaded(self) -> None:
        if self._loaded:
            return
        with self._lock:
            if self._loaded:
                return
            use_cuda = (self.req_device == "cuda") or (self.req_device == "auto" and torch.cuda.is_available())
            self.device = torch.device("cuda:0" if use_cuda else "cpu")
            # Official RVC rule: disable fp16 on NVIDIA GTX 16xx (1650/1660) to eliminate Turing fp16 vocoder artifacts
            force_fp32 = os.environ.get("TTS_RVC_FP32", "").strip().lower() in ("1", "true", "yes")
            is_gtx16 = False
            if use_cuda:
                try:
                    gpu_name = torch.cuda.get_device_name(0).upper()
                    is_gtx16 = ("16" in gpu_name) and ("V100" not in gpu_name)
                except Exception:
                    is_gtx16 = True
            self.is_half = bool(use_cuda and not is_gtx16 and not force_fp32)

            from transformers import HubertModel

            hubert = HubertModel.from_pretrained(self.contentvec_dir)
            hubert.eval()
            if self.is_half:
                hubert = hubert.half()
            self.hubert = hubert.to(self.device)

            # Keep RMVPE in fp32 on CUDA to prevent GTX 16xx Turing fp16 NaNs on long audio (~86 MiB extra)
            self.rmvpe = RMVPEExtractor(self.rmvpe_path, self.device, is_half=False)

            ckpt = torch.load(self.model_pth, map_location="cpu", weights_only=False)
            cfg = list(ckpt["config"])
            self.tgt_sr = int(cfg[-1])
            net_g = SynthesizerTrnMs768NSFsid(*cfg)
            net_g.load_state_dict(ckpt["weight"], strict=True)
            net_g.eval()
            net_g.remove_weight_norm()
            if self.is_half:
                net_g = net_g.half()
            self.net_g = net_g.to(self.device)

            if self.index_path and pathlib.Path(self.index_path).is_file():
                try:
                    import faiss

                    self.faiss_index = faiss.read_index(self.index_path)
                    self.big_npy = self.faiss_index.reconstruct_n(0, self.faiss_index.ntotal)
                except Exception:
                    self.faiss_index = None
                    self.big_npy = None

            self._loaded = True
            gc.collect()
            if use_cuda:
                torch.cuda.empty_cache()

    def unload(self) -> bool:
        with self._lock:
            if not self._loaded:
                return False
            self.hubert = None
            self.rmvpe = None
            self.net_g = None
            self.faiss_index = None
            self.big_npy = None
            self._loaded = False
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.synchronize()
                torch.cuda.empty_cache()
                if hasattr(torch.cuda, "ipc_collect"):
                    torch.cuda.ipc_collect()
            return True

    @staticmethod
    def _f0_to_coarse(f0: np.ndarray) -> np.ndarray:
        f0_min = 50.0
        f0_max = 1100.0
        f0_mel_min = 1127.0 * np.log(1.0 + f0_min / 700.0)
        f0_mel_max = 1127.0 * np.log(1.0 + f0_max / 700.0)
        f0_mel = 1127.0 * np.log(1.0 + f0 / 700.0)
        f0_mel[f0_mel > 0] = (f0_mel[f0_mel > 0] - f0_mel_min) * 254.0 / (f0_mel_max - f0_mel_min) + 1.0
        f0_mel[f0_mel <= 1.0] = 1.0
        f0_mel[f0_mel > 255.0] = 255.0
        return np.rint(f0_mel).astype(np.int64)

    @staticmethod
    def _match_rms(src_16k: np.ndarray, out_audio: np.ndarray, out_sr: int, mix_rate: float = 0.25) -> np.ndarray:
        if mix_rate >= 1.0:
            return out_audio
        import librosa

        rms1 = librosa.feature.rms(y=src_16k, frame_length=16000 // 2 * 2, hop_length=16000 // 2)
        rms1 = torch.from_numpy(rms1).float().unsqueeze(0)
        rms1 = F.interpolate(rms1, size=out_audio.shape[0], mode="linear", align_corners=False).squeeze().numpy()
        rms1 = np.maximum(rms1, 1e-5)

        rms2 = librosa.feature.rms(y=out_audio, frame_length=out_sr // 2 * 2, hop_length=out_sr // 2)
        rms2 = torch.from_numpy(rms2).float().unsqueeze(0)
        rms2 = F.interpolate(rms2, size=out_audio.shape[0], mode="linear", align_corners=False).squeeze().numpy()
        rms2 = np.maximum(rms2, 1e-6)

        adjusted = out_audio * (np.power(rms1, 1.0 - mix_rate) * np.power(rms2, mix_rate - 1.0))
        peak = float(np.max(np.abs(adjusted))) if adjusted.size else 0.0
        if peak > 0.96:
            adjusted = adjusted * (0.96 / peak)
        return adjusted.astype(np.float32)

    @torch.inference_mode()
    def convert(
        self,
        audio: np.ndarray,
        sr: int,
        f0_up_key: float = 1.5,
        index_rate: float = 0.45,
        protect: float = 0.40,
        rms_mix_rate: float = 0.10,
        sid: int = 0,
    ) -> tuple[np.ndarray, int]:
        """Convert input mono audio into target RVC v2 speaker voice, returning (float32_wav, tgt_sr)."""
        self._ensure_loaded()
        import scipy.signal as sig
        import soxr

        wav = np.asarray(audio, dtype=np.float32)
        if wav.ndim > 1:
            wav = wav.mean(axis=1)
        if sr != 16000:
            wav_16k = soxr.resample(wav, sr, 16000).astype(np.float32)
        else:
            wav_16k = wav.copy()

        # High-pass filter at 48 Hz (official RVC preprocessing to prevent DC/rumble artifacts)
        bh, ah = sig.butter(N=5, Wn=48, btype="high", fs=16000)
        wav_16k = sig.filtfilt(bh, ah, wav_16k).astype(np.float32)

        # Pad 0.35s reflect on both sides for clean edge F0 & conv context, then trim
        pad_16k = int(0.35 * 16000)
        pad_out = int(0.35 * self.tgt_sr)
        wav_pad = np.pad(wav_16k, (pad_16k, pad_16k), mode="reflect")

        with self._lock:
            # 1. Extract RMVPE F0 (10ms hop -> 100 Hz) with light median smoothing
            f0 = self.rmvpe.infer_from_audio(wav_pad, thred=0.03)
            if f0.size >= 3:
                f0_med = sig.medfilt(f0, kernel_size=3)
                voiced_mask = (f0 > 0) & (f0_med > 0)
                f0 = np.where(voiced_mask, f0_med, f0)
            if f0_up_key != 0.0:
                f0 = f0 * (2.0 ** (float(f0_up_key) / 12.0))
            pitch = self._f0_to_coarse(f0)

            # 2. Extract ContentVec 768-dim features (20ms hop -> upsample 2x to 10ms)
            feats_in = torch.from_numpy(wav_pad).to(self.device)
            feats_in = feats_in.half() if self.is_half else feats_in.float()
            feats = self.hubert(feats_in.unsqueeze(0)).last_hidden_state  # [1, T_50, 768]
            feats0 = feats.clone() if (protect < 0.5 and self.faiss_index is not None) else None

            # 3. Optional FAISS speaker feature retrieval (blends Kurisu vocal timbre!)
            if self.faiss_index is not None and self.big_npy is not None and index_rate > 0.0:
                npy = feats[0].float().cpu().numpy().astype(np.float32)
                score, ix = self.faiss_index.search(npy, k=8)
                weight = np.square(1.0 / np.maximum(score, 1e-6))
                weight /= np.sum(weight, axis=1, keepdims=True)
                retrieved = np.sum(self.big_npy[ix] * np.expand_dims(weight, axis=2), axis=1)
                blended = retrieved * float(index_rate) + (1.0 - float(index_rate)) * npy
                feats = torch.from_numpy(blended).unsqueeze(0).to(self.device)
                feats = feats.half() if self.is_half else feats.float()

            feats = F.interpolate(feats.permute(0, 2, 1), scale_factor=2, mode="nearest").permute(0, 2, 1)
            if feats0 is not None:
                feats0 = F.interpolate(feats0.permute(0, 2, 1), scale_factor=2, mode="nearest").permute(0, 2, 1)

            p_len = min(feats.shape[1], len(f0))
            feats = feats[:, :p_len, :]
            pitch_t = torch.from_numpy(pitch[:p_len]).unsqueeze(0).long().to(self.device)
            pitchf_t = torch.from_numpy(f0[:p_len]).unsqueeze(0).float().to(self.device)

            # Protect unvoiced consonants / breathiness for crisp Vietnamese articulation
            if feats0 is not None:
                feats0 = feats0[:, :p_len, :]
                pitchff = pitchf_t.clone()
                pitchff[pitchf_t > 0] = 1.0
                pitchff[pitchf_t < 1] = float(protect)
                pitchff = pitchff.unsqueeze(-1).to(feats.dtype)
                feats = feats * pitchff + feats0 * (1.0 - pitchff)

            p_len_t = torch.tensor([p_len], dtype=torch.long, device=self.device)
            sid_t = torch.tensor([int(sid)], dtype=torch.long, device=self.device)
            out = self.net_g.infer(feats, p_len_t, pitch_t, pitchf_t, sid_t)[0, 0].float().cpu().numpy()

        # Trim padding cleanly
        if out.shape[0] > 2 * pad_out + 100:
            out = out[pad_out:-pad_out]
        out = np.nan_to_num(out, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32)
        out = self._match_rms(wav_16k, out, self.tgt_sr, mix_rate=rms_mix_rate)
        peak = float(np.max(np.abs(out))) if out.size else 0.0
        if peak > 0.96:
            out = out * (0.96 / peak)
        return out.astype(np.float32), self.tgt_sr
