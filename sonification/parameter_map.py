"""Parameter-mapping sonification engine.

Maps scientific data parameters (solar wind speed, density, magnetic field, etc.)
to audio control curves: pitch, amplitude, filter cutoff, distortion.
"""

import numpy as np
from scipy.signal import butter, sosfilt

from sonification.mix import apply_envelope, normalize
from config import VP_RANGE, FREQ_RANGE, NP_RANGE, AMP_RANGE_DB, DST_QUIET, DST_STORM, SAMPLE_RATE


def map_value(value, src_low, src_high, dst_low, dst_high, clip: bool = True):
    """Map a value from source range to destination range."""
    if clip:
        value = np.clip(value, src_low, src_high)
    ratio = (value - src_low) / (src_high - src_low) if src_high != src_low else 0.5
    return ratio * (dst_high - dst_low) + dst_low


def _interpolate_to_audio_rate(data: np.ndarray, target_len: int) -> np.ndarray:
    """Upsample data array to target length using linear interpolation."""
    x_old = np.linspace(0, target_len, len(data))
    x_new = np.arange(target_len)
    return np.interp(x_new, x_old, data)


def solar_wind_sonify(
    vp: np.ndarray,
    np_: np.ndarray,
    bgsm: np.ndarray,
    dst: np.ndarray,
    duration_sec: float = 30,
    sample_rate: int = SAMPLE_RATE,
) -> np.ndarray:
    """Map solar wind parameters to audio.

    Args:
        vp: Solar wind speed array (km/s).
        np_: Proton density array (/cc).
        bgsm: Magnetic field array, shape (N, 3) — Bx, By, Bz in GSM.
        dst: DST index array (nT).
        duration_sec: Output audio duration.
        sample_rate: Audio sample rate.

    Returns:
        Float32 mono audio array.
    """
    n_samples = int(sample_rate * duration_sec)

    # Interpolate data to audio rate
    vp_audio = _interpolate_to_audio_rate(vp, n_samples)
    np_audio = _interpolate_to_audio_rate(np_, n_samples)
    dst_audio = _interpolate_to_audio_rate(dst, n_samples)

    # B-field magnitude
    b_mag = np.sqrt(np.sum(bgsm ** 2, axis=1))
    b_mag_audio = _interpolate_to_audio_rate(b_mag, n_samples)

    # --- Audio control curves ---
    # Pitch: solar wind speed -> frequency
    freq = map_value(vp_audio, VP_RANGE[0], VP_RANGE[1], FREQ_RANGE[0], FREQ_RANGE[1])
    freq = np.clip(freq, 20, sample_rate // 2)

    # Amplitude: proton density -> dB gain
    amp_linear = map_value(np_audio, NP_RANGE[0], NP_RANGE[1], AMP_RANGE_DB[0], AMP_RANGE_DB[1])
    amp_linear = 10 ** (amp_linear / 20)  # dB to linear

    # Brightness: magnetic field -> lowpass cutoff
    brightness = map_value(b_mag_audio, 1.0, 30.0, 200.0, sample_rate // 4)

    # Distortion: DST storminess -> saturation amount
    storminess = np.clip((DST_QUIET - dst_audio) / (DST_QUIET - DST_STORM), 0, 1)

    # --- Carrier generation ---
    t = np.linspace(0, duration_sec, n_samples, endpoint=False)
    phase = 2 * np.pi * np.cumsum(freq) / sample_rate
    carrier = np.sin(phase)

    # Add harmonics
    carrier2 = np.sin(2 * phase) * 0.3
    carrier3 = np.sin(3 * phase) * 0.15
    audio = carrier + carrier2 + carrier3

    # Apply amplitude
    audio = audio * amp_linear

    # Apply low-pass filter (brightness control)
    # Use a time-varying filter by chunking
    chunk_size = sample_rate // 10  # 100ms chunks
    n_chunks = (len(audio) + chunk_size - 1) // chunk_size
    filtered = np.empty_like(audio)
    for i in range(n_chunks):
        start = i * chunk_size
        end = min(start + chunk_size, len(audio))
        chunk = audio[start:end]
        cutoff = brightness[start]
        if cutoff > 50:
            sos = butter(2, cutoff, btype="low", fs=sample_rate, output="sos")
            filtered[start:end] = sosfilt(sos, chunk)
        else:
            filtered[start:end] = chunk

    # Apply distortion for storm events
    distortion_amount = np.mean(storminess)
    if distortion_amount > 0.1:
        gain = 1 + distortion_amount * 2
        filtered = np.tanh(filtered * gain)  # soft clip

    # Envelope
    filtered = apply_envelope(filtered, sample_rate, attack_sec=0.02, release_sec=0.1)

    return normalize(filtered.astype(np.float32))


# Re-export for convenience
__all__ = ["solar_wind_sonify", "map_value"]
