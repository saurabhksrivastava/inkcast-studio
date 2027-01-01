from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np
import soundfile as sf


def load_audio(path: Path) -> tuple[np.ndarray, int]:
    data, sr = sf.read(str(path), always_2d=False)
    if data.ndim > 1:
        data = data.mean(axis=1)
    return data.astype(np.float32), int(sr)


def save_wav(path: Path, samples: np.ndarray, sample_rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -1.0, 1.0).astype(np.float32)
    sf.write(str(path), clipped, sample_rate, subtype="PCM_16")


def silence(duration: float, sample_rate: int) -> np.ndarray:
    n = max(0, int(round(duration * sample_rate)))
    return np.zeros(n, dtype=np.float32)


def resample(samples: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr or len(samples) == 0:
        return samples.astype(np.float32)
    duration = len(samples) / src_sr
    dst_len = max(1, int(round(duration * dst_sr)))
    x_old = np.linspace(0.0, 1.0, num=len(samples), endpoint=False)
    x_new = np.linspace(0.0, 1.0, num=dst_len, endpoint=False)
    return np.interp(x_new, x_old, samples).astype(np.float32)


def change_speed(samples: np.ndarray, speed: float) -> np.ndarray:
    if abs(speed - 1.0) < 1e-3 or len(samples) == 0:
        return samples
    dst_len = max(1, int(round(len(samples) / speed)))
    x_old = np.linspace(0.0, 1.0, num=len(samples), endpoint=False)
    x_new = np.linspace(0.0, 1.0, num=dst_len, endpoint=False)
    return np.interp(x_new, x_old, samples).astype(np.float32)


def change_pitch(samples: np.ndarray, pitch: float) -> np.ndarray:
    """Pitch shift by resampling then restoring duration."""
    if abs(pitch - 1.0) < 1e-3 or len(samples) == 0:
        return samples
    shifted_len = max(1, int(round(len(samples) / pitch)))
    x_old = np.linspace(0.0, 1.0, num=len(samples), endpoint=False)
    x_mid = np.linspace(0.0, 1.0, num=shifted_len, endpoint=False)
    shifted = np.interp(x_mid, x_old, samples)
    x_back = np.linspace(0.0, 1.0, num=len(samples), endpoint=False)
    x_shift = np.linspace(0.0, 1.0, num=len(shifted), endpoint=False)
    return np.interp(x_back, x_shift, shifted).astype(np.float32)


def apply_gain(samples: np.ndarray, gain: float) -> np.ndarray:
    return (samples * gain).astype(np.float32)


def loop_samples(samples: np.ndarray, sample_rate: int, duration: float) -> np.ndarray:
    need = max(1, int(round(duration * sample_rate)))
    if len(samples) == 0:
        return silence(duration, sample_rate)
    if len(samples) >= need:
        return samples[:need]
    reps = int(math.ceil(need / len(samples)))
    return np.tile(samples, reps)[:need]


def mix_clips(
    clips: list[tuple],
    sample_rate: int,
    duration: float | None = None,
) -> np.ndarray:
    if not clips:
        return silence(duration or 0.5, sample_rate)
    end = duration or 0.0
    prepared: list[tuple[np.ndarray, int]] = []
    for item in clips:
        samples, sr, start = item[0], item[1], item[2]
        volume = float(item[3]) if len(item) > 3 else 1.0
        loop = bool(item[4]) if len(item) > 4 else False
        clip_duration = float(item[5]) if len(item) > 5 and item[5] is not None else None
        audio = resample(samples, sr, sample_rate) * volume
        if loop and clip_duration:
            audio = loop_samples(audio, sample_rate, clip_duration)
        elif clip_duration:
            audio = audio[: max(1, int(round(clip_duration * sample_rate)))]
        start_i = max(0, int(round(start * sample_rate)))
        prepared.append((audio.astype(np.float32), start_i))
        end = max(end, (start_i + len(audio)) / sample_rate)
    out = np.zeros(max(1, int(math.ceil(end * sample_rate)) + sample_rate // 10), dtype=np.float32)
    for audio, start_i in prepared:
        stop = min(len(out), start_i + len(audio))
        out[start_i:stop] += audio[: stop - start_i]
    peak = float(np.max(np.abs(out))) if len(out) else 0.0
    if peak > 0.98:
        out *= 0.98 / peak
    return out


def waveform_peaks(samples: np.ndarray, buckets: int = 240) -> list[float]:
    if len(samples) == 0:
        return [0.0] * buckets
    bucket = max(1, len(samples) // buckets)
    peaks = []
    for i in range(buckets):
        chunk = samples[i * bucket : (i + 1) * bucket]
        peaks.append(float(np.max(np.abs(chunk))) if len(chunk) else 0.0)
    return peaks


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        frames = handle.getnframes()
        rate = handle.getframerate() or 1
        return frames / float(rate)
