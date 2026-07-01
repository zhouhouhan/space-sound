"""Live Generator UI — fetch real NASA data per body, sonify with unique algorithms."""

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from config import SAMPLE_RATE
from data.fetch_hapi import hapi_data
from data.cache import load as cache_load, save as cache_save
from sonification.parameter_map import solar_wind_sonify
from sonification.planetary_ambient import generate_planet_ambient
from sonification.mix import audio_to_wav_bytes, normalize, lowpass_filter
from planets.catalog import get_profile
from i18n import _


# ── Per-body data profiles ──────────────────────────────────────

BODY_DATA_CONFIG = {
    "Sun": {
        "dataset": "OMNI2_H0_MRG1HR",
        "params": ["Vp", "Np", "DST1800"],
        "label": "Solar Wind Speed + Density + DST",
    },
    "Earth": {
        "dataset": "OMNI2_H0_MRG1HR",
        "params": ["Vp", "DST1800"],
        "label": "Solar Wind Speed + DST",
    },
}


def _fetch_nasa_data(body: str, start: str, end: str) -> dict | None:
    """Try to fetch real NASA data for the given body. Returns None on failure."""
    cfg = BODY_DATA_CONFIG.get(body)
    if not cfg:
        return None
    try:
        cached = cache_load(cfg["dataset"], cfg["params"], start, end, ttl_hours=0)
        if cached:
            return cached
        raw = hapi_data(cfg["dataset"], cfg["params"], start, end)
        result = {}
        for p in cfg["params"]:
            arr = raw.get(p, np.array([]))
            if len(arr) == 0:
                return None
            result[p] = arr
        # Also compute magnetic field magnitude from BGSM if available
        b_cols = [k for k in raw.keys() if k.startswith("B") and k != "BGSM"]
        if len(b_cols) >= 3:
            b_arr = np.column_stack([raw[k] for k in b_cols[:3]])
            result["BGSM"] = b_arr
        else:
            result["BGSM"] = np.column_stack([np.ones_like(arr) * 5] * 3)
        cache_save(cfg["dataset"], cfg["params"], start, end, result)
        return result
    except Exception:
        return None


def _generate_synthetic_solar_wind(n_points: int = 100) -> dict:
    """Synthetic solar wind data as fallback."""
    np.random.seed(42)
    t = np.linspace(0, 1, n_points)
    vp = 400 + 50 * np.sin(2 * np.pi * 2 * t) + 100 * np.exp(-((t - 0.3) ** 2) / 0.01) + np.random.normal(0, 10, n_points)
    np_ = 8 + 5 * np.sin(2 * np.pi * 3 * t + 1) + 15 * np.exp(-((t - 0.7) ** 2) / 0.02) + np.random.normal(0, 1, n_points)
    bgsm = np.column_stack([
        5 + 3 * np.sin(2 * np.pi * 1.5 * t) + np.random.normal(0, 0.5, n_points),
        3 + 2 * np.sin(2 * np.pi * 2 * t + 0.5) + np.random.normal(0, 0.5, n_points),
        2 + np.sin(2 * np.pi * 1.8 * t + 1) + np.random.normal(0, 0.3, n_points),
    ])
    dst = -20 - 40 * np.exp(-((t - 0.3) ** 2) / 0.015) + np.random.normal(0, 2, n_points)
    return {"Vp": vp, "Np": np_, "BGSM": bgsm, "DST1800": dst}


def _plot_waveform(audio: np.ndarray, sample_rate: int, lang: str = "en") -> plt.Figure:
    """Waveform + spectrogram figure."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 4), facecolor="#0a0a1a")
    t = np.linspace(0, len(audio) / sample_rate, len(audio))
    ax1.plot(t, audio, color="#6060ff", linewidth=0.3)
    ax1.set_facecolor("#0a0a1a")
    ax1.tick_params(colors="#8080a0")
    ax1.set_xlabel("Time (s)" if lang == "en" else "时间 (秒)", color="#8080a0")
    ax1.set_ylabel("Amplitude" if lang == "en" else "振幅", color="#8080a0")
    ax1.set_title("Waveform" if lang == "en" else "波形", color="#c0c0ff")
    try:
        from scipy.signal import spectrogram
        f, t_spec, Sxx = spectrogram(audio, sample_rate, nperseg=512)
        ax2.pcolormesh(t_spec, f, 10 * np.log10(Sxx + 1e-10), shading="gouraud", cmap="inferno")
    except Exception:
        pass
    ax2.set_facecolor("#0a0a1a")
    ax2.tick_params(colors="#8080a0")
    ax2.set_xlabel("Time (s)" if lang == "en" else "时间 (秒)", color="#8080a0")
    ax2.set_ylabel("Frequency (Hz)" if lang == "en" else "频率 (Hz)", color="#8080a0")
    ax2.set_title("Spectrogram" if lang == "en" else "频谱图", color="#c0c0ff")
    plt.tight_layout()
    return fig


def _sonify_real_data(body: str, data: dict, duration_sec: float, sample_rate: int, brightness: float, reverb_amt: float) -> np.ndarray:
    """Sonify real NASA data using appropriate algorithm per body."""
    profile = get_profile(body)
    stype = profile.get("sonification_type", "ambient")

    if stype in ("parameter_map",) and all(k in data for k in ("Vp", "Np", "BGSM", "DST1800")):
        audio = solar_wind_sonify(
            vp=data["Vp"], np_=data["Np"], bgsm=data["BGSM"], dst=data["DST1800"],
            duration_sec=duration_sec, sample_rate=sample_rate,
        )
    elif stype in ("mixed",) and "Vp" in data:
        # Blend data-driven + ambient
        data_audio = solar_wind_sonify(
            vp=data["Vp"],
            np_=data.get("Np", np.array([5] * len(data["Vp"]))),
            bgsm=data.get("BGSM", np.column_stack([np.ones(len(data["Vp"])) * 5] * 3)),
            dst=data.get("DST1800", np.array([-20] * len(data["Vp"]))),
            duration_sec=duration_sec, sample_rate=sample_rate,
        )
        ambient = generate_planet_ambient(body, duration_sec, sample_rate)
        audio = (data_audio * 0.6 + ambient * 0.4)
        audio = normalize(audio)
    else:
        audio = generate_planet_ambient(body, duration_sec, sample_rate)

    # Apply user post-processing
    if brightness < 0.95:
        cutoff = max(50, brightness * 4000)
        audio = lowpass_filter(audio, cutoff, sample_rate)
    if reverb_amt > 0.01:
        delay_samples = int((0.2 + reverb_amt * 0.5) * sample_rate)
        wet = np.zeros_like(audio)
        wet[delay_samples:] = audio[:-delay_samples] * reverb_amt * 0.4
        audio = audio + wet
        audio = normalize(audio)

    return audio


def render_live_generator():
    st.header(_("gen.header"))
    st.markdown(_("gen.subtitle"))

    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input(_("gen.start_date"), value=None)
        end_date = st.date_input(_("gen.end_date"), value=None)
    with col2:
        bodies = ["Sun", "Earth", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"]
        body = st.selectbox(_("gen.body"), bodies)

    with st.expander(_("gen.params"), expanded=True):
        col_a, col_b, col_c, col_d = st.columns(4)
        with col_a:
            pitch_min = st.slider(_("gen.min_pitch"), 20, 200, 40, key="lg_pmin")
            pitch_max = st.slider(_("gen.max_pitch"), 200, 2000, 600, key="lg_pmax")
        with col_b:
            speed = st.slider(_("gen.speed"), 0.25, 4.0, 1.0, 0.25, key="lg_speed")
        with col_c:
            brightness = st.slider(_("gen.brightness"), 0.0, 1.0, 0.5, key="lg_bri")
        with col_d:
            reverb_amt = st.slider(_("gen.reverb"), 0.0, 1.0, 0.3, key="lg_rev")

    duration = st.slider(_("gen.duration"), 10, 60, 30, 5)

    fetch_btn = st.button(_("gen.fetch"), type="primary", use_container_width=True)

    if fetch_btn:
        if not start_date or not end_date:
            st.warning(_("gen.warn_dates"))
            st.stop()

        lang = st.session_state.get("lang", "en")

        with st.status(_("gen.fetching"), expanded=True) as status:
            st.write(_("gen.connecting"))
            data = _fetch_nasa_data(body, str(start_date), str(end_date))

            if data is not None:
                n = len(data.get("Vp", data.get(next(iter(data)), [])))
                st.write(_("gen.downloaded", n=n))
            else:
                st.write(_("gen.synthetic"))
                data = _generate_synthetic_solar_wind()
                n = len(data["Vp"])
                # Also set default body data including BGSM
                data["BGSM"] = data.get("BGSM", np.column_stack([np.ones(n) * 5] * 3))
                if "Np" not in data:
                    data["Np"] = np.ones(n) * 5
                if "DST1800" not in data:
                    data["DST1800"] = np.ones(n) * -20

            status.update(label=_("gen.sonifying"), state="running")
            st.write(_("gen.sonifying"))

            audio = _sonify_real_data(
                body, data, duration / speed, SAMPLE_RATE, brightness, reverb_amt,
            )
            wav_bytes = audio_to_wav_bytes(audio, SAMPLE_RATE)
            status.update(label=_("gen.done"), state="complete")

        # ── Results ──
        st.audio(wav_bytes, format="audio/wav")
        st.download_button(
            label=_("gen.download_wav"),
            data=wav_bytes,
            file_name=f"space_{body.lower()}_{start_date}.wav",
            mime="audio/wav",
        )
        fig = _plot_waveform(audio, SAMPLE_RATE, lang)
        st.pyplot(fig)
        plt.close(fig)

        # Show data info
        with st.expander(_("gen.data_count", n=n), expanded=False):
            st.code(f"Body: {body}\nDuration: {duration/speed:.1f}s\nSample Rate: {SAMPLE_RATE}Hz")
    else:
        st.info(_("gen.hint"))
