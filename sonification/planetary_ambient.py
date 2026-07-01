"""Planetary ambient sound synthesis — unique algorithm per celestial body.

Each planet uses a fundamentally different synthesis technique:
  - Sun:       granular synthesis + parameter-mapped solar wind
  - Mercury:   ring modulation + high-frequency metallic resonance
  - Venus:     sub-bass drone + thick reverb + infrasonic pulses
  - Earth:     multi-layer: ionospheric chorus + magnetic drone + wind
  - Mars:      resonant filter sweeps + granular dust bursts
  - Jupiter:   FM synthesis bass + decametric radio crackle
  - Saturn:    Karplus-Strong ringing + shimmer modulation
  - Uranus:    phase-modulated thin harmonics + cold reverb
  - Neptune:   high-pass filtered noise + pitch-swept whistles
  - Pluto:     barely-audible whisper + deep space reverb
"""

import numpy as np
from scipy.signal import butter, sosfilt

from sonification.mix import apply_envelope, normalize


# ─── Shared helpers ───────────────────────────────────────────────

def _lfo(freq: float, n_samples: int, sample_rate: int) -> np.ndarray:
    """Low-frequency oscillator, returns 0..1 range."""
    t = np.arange(n_samples) / sample_rate
    return 0.5 * (1 + np.sin(2 * np.pi * freq * t))


def _pink_noise(n: int) -> np.ndarray:
    """Pink noise via Voss-McCartney algorithm."""
    white = np.random.uniform(-1, 1, n)
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    from scipy.signal import filtfilt
    return filtfilt(b, a, white)


def _add_reverb(audio: np.ndarray, amount: float, sample_rate: int, delay_sec: float = 0.4) -> np.ndarray:
    """Feedback delay reverb."""
    if amount < 0.01:
        return audio
    delay_samples = int(delay_sec * sample_rate)
    wet = np.zeros_like(audio)
    wet[delay_samples:] = audio[:-delay_samples] * amount * 0.5
    for _ in range(4):
        delayed = np.zeros_like(wet)
        delayed[delay_samples:] = wet[:-delay_samples] * 0.3
        wet += delayed
        wet = normalize(wet)
    return audio * (1 - amount * 0.3) + wet * amount


def _resonator(audio: np.ndarray, freq: float, q: float, sample_rate: int) -> np.ndarray:
    """Apply a resonant bandpass filter."""
    w0 = freq / (sample_rate / 2)
    if w0 <= 0 or w0 >= 1:
        return audio
    b, a = butter(2, [w0 * 0.9, w0 * 1.1], btype="band")
    return sosfilt(butter(2, [w0 * 0.9, w0 * 1.1], btype="band", output="sos"), audio)


# ─── Per-planet generators ────────────────────────────────────────

def _generate_sun(duration_sec: float, sample_rate: int) -> np.ndarray:
    """Granular synthesis: crackling plasma + solar wind roar."""
    n = int(sample_rate * duration_sec)
    t = np.arange(n) / sample_rate

    # Layer 1: continuous roar (filtered saw with slow pitch variation)
    pitch_mod = 80 + 60 * np.sin(2 * np.pi * 0.08 * t)
    phase = 2 * np.pi * np.cumsum(pitch_mod) / sample_rate
    roar = 0.5 * np.sin(phase) + 0.3 * np.sin(2 * phase) + 0.15 * np.sin(3 * phase)
    roar *= _lfo(0.15, n, sample_rate) * 0.8 + 0.2

    # Layer 2: granular crackles (random impulses)
    grains = np.zeros(n)
    n_grains = int(duration_sec * 12)
    for _ in range(n_grains):
        pos = np.random.randint(0, n - int(sample_rate * 0.1))
        length = int(sample_rate * (0.02 + np.random.random() * 0.08))
        if pos + length > n:
            continue
        freq = 200 + np.random.random() * 800
        g_t = np.arange(length) / sample_rate
        grain = np.sin(2 * np.pi * freq * g_t) * np.exp(-g_t * 20)
        grain *= np.random.uniform(0.2, 0.6)
        grains[pos:pos + length] += grain[:min(length, n - pos)]

    # Layer 3: low rumble
    rumble = _pink_noise(n) * 0.15
    sos = butter(2, 150, btype="low", fs=sample_rate, output="sos")
    rumble = sosfilt(sos, rumble)

    audio = roar + grains * 0.5 + rumble
    audio = _add_reverb(audio, 0.15, sample_rate, delay_sec=0.2)
    return audio


def _generate_mercury(duration_sec: float, sample_rate: int) -> np.ndarray:
    """Ring modulation: thin, metallic, fast tremolo."""
    n = int(sample_rate * duration_sec)
    t = np.arange(n) / sample_rate

    # Carrier: high-frequency sine
    carrier = np.sin(2 * np.pi * 900 * t)

    # Modulator: fast tremolo + ring mod
    mod = np.sin(2 * np.pi * 25 * t) + 0.5 * np.sin(2 * np.pi * 37 * t)
    mod = mod * 0.5 + 0.5

    # Ring modulation
    ring = carrier * mod
    ring += np.sin(2 * np.pi * 1200 * t) * 0.3 * (1 + np.sin(2 * np.pi * 19 * t)) * 0.5

    # Metallic resonance bursts
    bursts = np.zeros(n)
    n_bursts = int(duration_sec * 3)
    for _ in range(n_bursts):
        pos = np.random.randint(0, n - 2000)
        b_t = np.arange(2000) / sample_rate
        burst = np.sin(2 * np.pi * 1500 * b_t) * np.exp(-b_t * 15)
        burst += np.sin(2 * np.pi * 2200 * b_t) * 0.3 * np.exp(-b_t * 20)
        bursts[pos:pos + 2000] = burst * np.random.uniform(0.1, 0.3)

    audio = ring * 0.6 + bursts
    audio = apply_envelope(audio, sample_rate, attack_sec=0.3, release_sec=0.5)
    return audio


def _generate_venus(duration_sec: float, sample_rate: int) -> np.ndarray:
    """Sub-bass drone + infrasonic pulses, thick atmosphere."""
    n = int(sample_rate * duration_sec)
    t = np.arange(n) / sample_rate

    # Layer 1: deep sub-bass (18 Hz, felt more than heard)
    bass = np.sin(2 * np.pi * 18 * t) * 0.5
    bass += np.sin(2 * np.pi * 36 * t) * 0.3
    bass += np.sin(2 * np.pi * 54 * t) * 0.15

    # Slow amplitude breathing
    bass *= _lfo(0.06, n, sample_rate) * 0.4 + 0.6

    # Layer 2: low rumbling noise
    rumble = _pink_noise(n) * 0.4
    sos = butter(2, 200, btype="low", fs=sample_rate, output="sos")
    rumble = sosfilt(sos, rumble)
    rumble *= _lfo(0.12, n, sample_rate)

    # Layer 3: infrasonic pressure pulses
    pulses = np.zeros(n)
    for i in range(int(duration_sec * 0.5)):
        pos = int(i * 2 * sample_rate + np.random.randint(-1000, 1000))
        if pos < 0 or pos >= n - sample_rate:
            continue
        p_t = np.arange(int(sample_rate * 1.5)) / sample_rate
        pulse = np.sin(2 * np.pi * 30 * p_t) * np.exp(-p_t * 2)
        pulses[pos:pos + len(pulse)] = pulse * 0.3

    audio = bass + rumble + pulses
    audio = _add_reverb(audio, 0.8, sample_rate, delay_sec=0.8)
    return audio


def _generate_earth(duration_sec: float, sample_rate: int) -> np.ndarray:
    """Multi-layer: ionospheric chirps + magnetic drone + wind."""
    n = int(sample_rate * duration_sec)
    t = np.arange(n) / sample_rate

    # Layer 1: magnetic field drone (evolving pitch)
    drone_freq = 120 + 20 * np.sin(2 * np.pi * 0.05 * t)
    phase = 2 * np.pi * np.cumsum(drone_freq) / sample_rate
    drone = 0.4 * np.sin(phase) + 0.2 * np.sin(2 * phase) + 0.1 * np.sin(3 * phase)
    drone *= _lfo(0.1, n, sample_rate) * 0.3 + 0.7

    # Layer 2: ionospheric chorus (ascending chirps)
    chirps = np.zeros(n)
    n_chirps = int(duration_sec * 1.2)
    for _ in range(n_chirps):
        pos = np.random.randint(0, n - int(sample_rate * 1.0))
        c_len = int(sample_rate * (0.3 + np.random.random() * 0.7))
        if pos + c_len > n:
            continue
        c_t = np.arange(c_len) / sample_rate
        f_start = 200 + np.random.random() * 300
        f_end = 600 + np.random.random() * 600
        freq_sweep = f_start + (f_end - f_start) * (c_t / c_t[-1])
        chirp_phase = 2 * np.pi * np.cumsum(freq_sweep) / sample_rate
        chirp = np.sin(chirp_phase) * np.exp(-c_t * 0.8)
        chirps[pos:pos + c_len] += chirp * np.random.uniform(0.15, 0.35)

    # Layer 3: wind (filtered noise)
    wind = np.random.uniform(-1, 1, n) * 0.2
    sos = butter(2, 800, btype="low", fs=sample_rate, output="sos")
    wind = sosfilt(sos, wind)
    wind *= _lfo(0.2, n, sample_rate)

    audio = drone + chirps + wind
    audio = _add_reverb(audio, 0.4, sample_rate, delay_sec=0.5)
    return audio


def _generate_mars(duration_sec: float, sample_rate: int) -> np.ndarray:
    """Resonant filter sweeps + granular dust bursts."""
    n = int(sample_rate * duration_sec)
    t = np.arange(n) / sample_rate

    # Layer 1: hollow resonant drone with slow sweep
    drone = np.sin(2 * np.pi * 90 * t) * 0.3 + np.sin(2 * np.pi * 135 * t) * 0.15
    # Chunk-based time-varying bandpass filter
    chunk_size = sample_rate // 4
    n_chunks = (n + chunk_size - 1) // chunk_size
    drone_res = np.empty(n)
    sweep_val = np.sin(2 * np.pi * 0.03 * np.arange(n_chunks) / (n_chunks / 6))
    for ci in range(n_chunks):
        cs = ci * chunk_size
        ce = min(cs + chunk_size, n)
        chunk = drone[cs:ce]
        cf_low = max(10, 200 + sweep_val[ci] * 150)
        cf_high = min(sample_rate // 2 - 1, 400 + sweep_val[ci] * 300)
        if cf_high > cf_low + 10:
            sos = butter(2, [cf_low, cf_high], btype="band", fs=sample_rate, output="sos")
            drone_res[cs:ce] = sosfilt(sos, chunk)
        else:
            drone_res[cs:ce] = chunk
    drone_res = np.clip(drone_res * 2, -1, 1)

    # Layer 2: dust bursts (granular)
    bursts = np.zeros(n)
    n_bursts = int(duration_sec * 0.6)
    for _ in range(n_bursts):
        pos = np.random.randint(0, n - int(sample_rate * 0.5))
        b_len = int(sample_rate * (0.1 + np.random.random() * 0.4))
        if pos + b_len > n:
            continue
        b_t = np.arange(b_len) / sample_rate
        burst = _pink_noise(b_len) * np.exp(-b_t * 5)
        sos_b = butter(2, 400 + np.random.random() * 600, btype="low", fs=sample_rate, output="sos")
        burst = sosfilt(sos_b, burst)
        bursts[pos:pos + b_len] += burst * np.random.uniform(0.15, 0.4)

    audio = drone_res + bursts
    audio = apply_envelope(audio, sample_rate, attack_sec=0.05, release_sec=0.8)
    audio = _add_reverb(audio, 0.4, sample_rate, delay_sec=0.6)
    return audio


def _generate_jupiter(duration_sec: float, sample_rate: int) -> np.ndarray:
    """FM synthesis bass + decametric radio crackles."""
    n = int(sample_rate * duration_sec)
    t = np.arange(n) / sample_rate

    # Layer 1: FM synthesis bass (modulator -> carrier)
    mod_freq = 5 + 3 * np.sin(2 * np.pi * 0.04 * t)
    mod_index = 2 + np.sin(2 * np.pi * 0.06 * t)
    modulator = mod_index * np.sin(2 * np.pi * mod_freq * t)
    carrier = np.sin(2 * np.pi * 35 * t + modulator)
    # Add harmonics
    carrier += 0.5 * np.sin(2 * np.pi * 70 * t + modulator * 0.5)
    carrier += 0.25 * np.sin(2 * np.pi * 105 * t + modulator * 0.25)
    carrier *= _lfo(0.08, n, sample_rate) * 0.3 + 0.7

    # Layer 2: decametric radio crackle (high-frequency bursts)
    crackles = np.zeros(n)
    n_crackles = int(duration_sec * 4)
    for _ in range(n_crackles):
        pos = np.random.randint(0, n - int(sample_rate * 0.05))
        c_len = int(sample_rate * (0.005 + np.random.random() * 0.04))
        if pos + c_len > n:
            continue
        c_freq = 800 + np.random.random() * 3000
        c_t = np.arange(c_len) / sample_rate
        crackle = np.sin(2 * np.pi * c_freq * c_t) * np.exp(-c_t * 30)
        crackles[pos:pos + c_len] += crackle * np.random.uniform(0.05, 0.2)

    audio = carrier + crackles
    audio = _add_reverb(audio, 0.5, sample_rate, delay_sec=0.7)
    return audio


def _generate_saturn(duration_sec: float, sample_rate: int) -> np.ndarray:
    """Karplus-Strong ringing + shimmer modulation."""
    n = int(sample_rate * duration_sec)

    # Layer 1: Karplus-Strough-like ringing tones
    rings = np.zeros(n)
    for base_freq in [95, 190, 285, 380]:
        delay = int(sample_rate / base_freq)
        buf = np.random.uniform(-0.5, 0.5, delay)
        ring = np.zeros(n)
        for i in range(n):
            ring[i] = buf[i % delay]
            buf[i % delay] = (buf[i % delay] + buf[(i + 1) % delay]) * 0.5 * 0.995
        ring *= _lfo(0.12 + base_freq * 0.0002, n, sample_rate)
        rings += ring * (0.3 / (base_freq / 95))

    # Layer 2: shimmer (high-frequency modulated noise)
    shimmer = _pink_noise(n)
    sos = butter(2, 2000, btype="high", fs=sample_rate, output="sos")
    shimmer = sosfilt(sos, shimmer)
    shimmer *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * np.arange(n) / sample_rate)
    shimmer *= 0.15

    audio = rings * 0.7 + shimmer
    audio = _add_reverb(audio, 0.6, sample_rate, delay_sec=0.5)
    # Add extra feedback for ethereal quality
    for _ in range(3):
        audio = _add_reverb(audio, 0.4, sample_rate, delay_sec=0.8)
    return audio


def _generate_uranus(duration_sec: float, sample_rate: int) -> np.ndarray:
    """Phase-modulated thin harmonics + cold reverb."""
    n = int(sample_rate * duration_sec)
    t = np.arange(n) / sample_rate

    # Thin high harmonics with phase modulation
    base = 350
    mod_signal = np.sin(2 * np.pi * 0.2 * t) * 0.5
    phase = 2 * np.pi * base * t + mod_signal
    wave = 0.4 * np.sin(phase)
    wave += 0.2 * np.sin(2 * phase + mod_signal * 0.3)
    wave += 0.1 * np.sin(3 * phase + mod_signal * 0.1)

    # Wispy tremolo
    wave *= _lfo(0.4, n, sample_rate) * 0.3 + 0.2

    # Gentle shimmer
    shimmer = _pink_noise(n) * 0.08
    sos = butter(2, 3000, btype="high", fs=sample_rate, output="sos")
    shimmer = sosfilt(sos, shimmer)

    audio = wave + shimmer
    # Cold, distant reverb
    audio = _add_reverb(audio, 0.7, sample_rate, delay_sec=1.0)
    return audio


def _generate_neptune(duration_sec: float, sample_rate: int) -> np.ndarray:
    """High-pass wind + pitch-swept whistles."""
    n = int(sample_rate * duration_sec)
    t = np.arange(n) / sample_rate

    # Layer 1: high-speed wind
    wind = np.random.uniform(-1, 1, n)
    sos = butter(2, 1000, btype="high", fs=sample_rate, output="sos")
    wind = sosfilt(sos, wind)
    wind *= _lfo(0.3, n, sample_rate) * 0.5 + 0.5
    # Gust modulation
    wind *= 0.5 + 0.5 * (np.sin(2 * np.pi * 0.05 * np.cumsum(np.random.uniform(-1, 1, n))) * 0.5 + 0.5)
    wind *= 0.3

    # Layer 2: pitch-swept whistles (Neptune's winds are fastest in solar system)
    whistles = np.zeros(n)
    n_whistles = int(duration_sec * 0.8)
    for _ in range(n_whistles):
        pos = np.random.randint(0, n - int(sample_rate * 1.0))
        w_len = int(sample_rate * (0.3 + np.random.random() * 0.7))
        if pos + w_len > n:
            continue
        w_t = np.arange(w_len) / sample_rate
        f_start = 300 + np.random.random() * 500
        f_end = 800 + np.random.random() * 1200
        freq_sweep = f_start + (f_end - f_start) * (w_t / w_t[-1]) ** 0.5
        w_phase = 2 * np.pi * np.cumsum(freq_sweep) / sample_rate
        whistle = np.sin(w_phase) * np.exp(-w_t * 1.5) * 0.2
        whistles[pos:pos + w_len] += whistle

    audio = wind + whistles
    audio = _add_reverb(audio, 0.3, sample_rate, delay_sec=0.3)
    return audio


def _generate_pluto(duration_sec: float, sample_rate: int) -> np.ndarray:
    """Barely-audible whisper + deep space reverb."""
    n = int(sample_rate * duration_sec)
    t = np.arange(n) / sample_rate

    # Layer 1: faint signal (barely above noise floor)
    whisper = np.sin(2 * np.pi * 60 * t) * 0.08
    whisper += np.sin(2 * np.pi * 120 * t) * 0.04
    whisper += np.sin(2 * np.pi * 180 * t) * 0.02
    whisper *= _lfo(0.03, n, sample_rate) * 0.5 + 0.5

    # Layer 2: very faint noise
    noise = _pink_noise(n) * 0.05
    sos = butter(2, 300, btype="low", fs=sample_rate, output="sos")
    noise = sosfilt(sos, noise)

    audio = whisper + noise
    # Massive reverb for that distant, cold feeling
    audio = _add_reverb(audio, 0.9, sample_rate, delay_sec=1.5)
    for _ in range(2):
        audio = _add_reverb(audio, 0.5, sample_rate, delay_sec=2.0)
    # Keep it quiet — Pluto is faint
    audio = audio * 0.15
    return audio.astype(np.float32)


# ─── Factory ──────────────────────────────────────────────────────

def generate_planet_ambient(name: str, duration_sec: float, sample_rate: int) -> np.ndarray:
    """Generate ambient sound for a named celestial body.

    Each body uses a completely different synthesis algorithm
    to create a genuinely distinct sonic character.
    """
    generators = {
        "Sun": _generate_sun,
        "Mercury": _generate_mercury,
        "Venus": _generate_venus,
        "Earth": _generate_earth,
        "Mars": _generate_mars,
        "Jupiter": _generate_jupiter,
        "Saturn": _generate_saturn,
        "Uranus": _generate_uranus,
        "Neptune": _generate_neptune,
        "Pluto": _generate_pluto,
    }
    gen = generators.get(name)
    if gen is None:
        raise ValueError(f"Unknown planet: {name}")

    audio = gen(duration_sec, sample_rate)
    audio = apply_envelope(audio, sample_rate, attack_sec=0.05, release_sec=0.5)
    return normalize(audio.astype(np.float32))
