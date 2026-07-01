"""Central configuration for Space Sound Environment Simulator."""

from pathlib import Path

# --- Paths ---
PROJECT_ROOT = Path(__file__).parent
OUTPUT_DIR = PROJECT_ROOT / "output"
CACHE_DIR = OUTPUT_DIR / "cache"
CACHED_SOUNDS_DIR = OUTPUT_DIR / "cached_sounds"
ASSETS_DIR = PROJECT_ROOT / "assets"
DEMO_SOUNDS_DIR = ASSETS_DIR / "demo_sounds"

# --- Audio ---
SAMPLE_RATE = 22050
DEFAULT_DURATION_SEC = 30
TARGET_DB = -3

# --- NASA HAPI ---
HAPI_SERVER = "https://cdaweb.gsfc.nasa.gov/hapi"
CACHE_TTL_HOURS = 24

# --- Dataset Catalog ---
DATASETS = {
    "OMNI2_H0_MRG1HR": {
        "description": "Merged OMNI solar wind data (1-hour cadence)",
        "parameters": ["Vp", "Np", "Tp", "BGSM", "DST1800", "AE_INDEX"],
        "start": "1974-01-01",
        "label": "OMNI Solar Wind (Hourly)",
    },
    "OMNI2_H0_MRG5MIN": {
        "description": "Merged OMNI solar wind data (5-min cadence)",
        "parameters": ["Vp", "Np", "Tp", "BGSM", "DST1800", "AE_INDEX"],
        "start": "1981-01-01",
        "label": "OMNI Solar Wind (5-min)",
    },
}

# --- Sonification Mapping Ranges ---
# Solar wind speed (km/s): typical range 250-900
VP_RANGE = (250, 900)
FREQ_RANGE = (80, 800)  # Hz

# Proton density (/cc): typical range 1-50
NP_RANGE = (1, 50)
AMP_RANGE_DB = (-20, -3)

# Magnetic field strength (nT): typical range 1-30
BF_RANGE = (1, 30)

# DST index (nT): quiet > -30, storm < -100
DST_QUIET = -30
DST_STORM = -100

# --- Planet Profiles ---
# Each body: carrier type, base freq, LFO rate, brightness, reverb
PLANET_PROFILES = {
    "Sun": {
        "carrier": "saw",
        "base_freq": 120,
        "mod_rate": 0.3,
        "brightness": 0.9,
        "reverb": 0.2,
        "data_source": "OMNI2_H0_MRG1HR",
        "sonification_type": "parameter_map",
    },
    "Mercury": {
        "carrier": "sine",
        "base_freq": 600,
        "mod_rate": 2.0,
        "brightness": 0.7,
        "reverb": 0.1,
        "data_source": None,
        "sonification_type": "ambient",
    },
    "Venus": {
        "carrier": "sine",
        "base_freq": 55,
        "mod_rate": 0.15,
        "brightness": 0.3,
        "reverb": 0.8,
        "data_source": None,
        "sonification_type": "ambient",
    },
    "Earth": {
        "carrier": "sine",
        "base_freq": 180,
        "mod_rate": 0.5,
        "brightness": 0.6,
        "reverb": 0.4,
        "data_source": "OMNI2_H0_MRG1HR",
        "sonification_type": "mixed",
    },
    "Mars": {
        "carrier": "triangle",
        "base_freq": 150,
        "mod_rate": 0.8,
        "brightness": 0.4,
        "reverb": 0.5,
        "data_source": None,
        "sonification_type": "ambient",
    },
    "Jupiter": {
        "carrier": "saw",
        "base_freq": 40,
        "mod_rate": 0.1,
        "brightness": 0.8,
        "reverb": 0.6,
        "data_source": None,
        "sonification_type": "ambient",
    },
    "Saturn": {
        "carrier": "triangle",
        "base_freq": 90,
        "mod_rate": 0.2,
        "brightness": 0.7,
        "reverb": 0.7,
        "data_source": None,
        "sonification_type": "ambient",
    },
    "Uranus": {
        "carrier": "sine",
        "base_freq": 300,
        "mod_rate": 1.0,
        "brightness": 0.5,
        "reverb": 0.5,
        "data_source": None,
        "sonification_type": "ambient",
    },
    "Neptune": {
        "carrier": "noise",
        "base_freq": 200,
        "mod_rate": 1.5,
        "brightness": 0.6,
        "reverb": 0.6,
        "data_source": None,
        "sonification_type": "ambient",
    },
    "Pluto": {
        "carrier": "sine",
        "base_freq": 100,
        "mod_rate": 0.05,
        "brightness": 0.2,
        "reverb": 0.9,
        "data_source": None,
        "sonification_type": "ambient",
    },
}

# --- Display Metadata ---
BODY_INFO = {
    "Sun": {
        "emoji": "☀️",
        "description": "A raging ball of plasma. Solar wind streams outward at 1.5 million km/h, carving a magnetic bubble through the solar system.",
    },
    "Mercury": {
        "emoji": "☿️",
        "description": "A scorched, airless world. Without a true atmosphere, the solar wind hits the surface directly.",
    },
    "Venus": {
        "emoji": "♀️",
        "description": "Shrouded in crushing CO₂ clouds. The thickest atmosphere in the inner solar system creates a deep, rumbling pressure.",
    },
    "Earth": {
        "emoji": "🌍",
        "description": "Our living world. The magnetosphere deflects solar wind, creating the eerie songs of the ionosphere.",
    },
    "Mars": {
        "emoji": "♂️",
        "description": "A cold desert world. Its thin atmosphere and weak magnetic field leave it exposed to the solar wind.",
    },
    "Jupiter": {
        "emoji": "🪐",
        "description": "The solar system's giant. Its intense magnetic field generates powerful radio emissions — the voice of a storm giant.",
    },
    "Saturn": {
        "emoji": "🪐",
        "description": "Lord of the rings. Saturn's kilometric radiation produces ethereal, ringing tones in the radio spectrum.",
    },
    "Uranus": {
        "emoji": "🪐",
        "description": "The ice giant on its side. A strangely tilted magnetic field creates wispy, cold harmonics.",
    },
    "Neptune": {
        "emoji": "🌊",
        "description": "The windiest planet. Supersonic gusts tear through its atmosphere, generating high-pitched hissing.",
    },
    "Pluto": {
        "emoji": "💫",
        "description": "The distant dwarf world. At 6 billion km from the Sun, the solar wind is barely a whisper.",
    },
}
