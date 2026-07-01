"""Mixing utilities: normalize, envelope, stereo pan, multi-layer mix."""

import numpy as np
from scipy.signal import butter, sosfilt


def normalize(audio: np.ndarray, target_db: float = -3) -> np.ndarray:
    """Normalize peak amplitude to target dB level."""
    peak = np.max(np.abs(audio))
    if peak < 1e-10:
        return audio
    target_amp = 10 ** (target_db / 20)
    return audio * (target_amp / peak)


def apply_envelope(audio: np.ndarray, sample_rate: int, attack_sec: float = 0.05, release_sec: float = 0.3) -> np.ndarray:
    """Apply attack and release envelopes (fade in / fade out)."""
    n = len(audio)
    attack_n = int(attack_sec * sample_rate)
    release_n = int(release_sec * sample_rate)

    envelope = np.ones(n)
    if attack_n > 0:
        envelope[:attack_n] = np.linspace(0, 1, attack_n)
    if release_n > 0:
        envelope[-release_n:] = np.linspace(1, 0, release_n)

    return audio * envelope


def stereo_pan(audio_mono: np.ndarray, pan: float) -> np.ndarray:
    """Pan a mono signal. pan=-1 (full left), 0 (center), +1 (full right)."""
    left_gain = np.clip(1 - max(pan, 0), 0, 1)
    right_gain = np.clip(1 + min(pan, 0), 0, 1)
    left = audio_mono * left_gain
    right = audio_mono * right_gain
    return np.column_stack([left, right])


def mix_layers(layers: list, sample_rate: int) -> np.ndarray:
    """Mix multiple audio layers with per-layer gain.

    Each layer: (audio_array: np.ndarray, gain: float)
    All arrays are padded/truncated to the longest length.
    """
    if not layers:
        return np.array([], dtype=np.float32)

    max_len = max(len(audio) for audio, _ in layers)
    mixed = np.zeros(max_len, dtype=np.float64)

    for audio, gain in layers:
        if len(audio) < max_len:
            padded = np.pad(audio, (0, max_len - len(audio)))
        else:
            padded = audio[:max_len]
        mixed += padded * gain

    return normalize(mixed.astype(np.float32))


def lowpass_filter(audio: np.ndarray, cutoff_hz: float, sample_rate: int, order: int = 2) -> np.ndarray:
    """Apply Butterworth low-pass filter."""
    if cutoff_hz <= 0 or cutoff_hz >= sample_rate / 2:
        return audio
    sos = butter(order, cutoff_hz, btype="low", fs=sample_rate, output="sos")
    return sosfilt(sos, audio)


def audio_to_wav_bytes(audio: np.ndarray, sample_rate: int) -> bytes:
    """Convert float32 numpy array to WAV bytes."""
    import soundfile as sf
    import io

    buf = io.BytesIO()
    sf.write(buf, audio, sample_rate, format="WAV", subtype="PCM_16")
    buf.seek(0)
    return buf.read()
