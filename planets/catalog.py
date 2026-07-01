"""Celestial body catalog — define sound profiles for each planet/star.

Each body has:
- A data source (or None for purely synthesized ambient sounds)
- A sonification type (parameter_map, ambient, mixed)
- Preset parameters for the sonification engine
- Display metadata (name, description, emoji)
"""

import numpy as np

from config import PLANET_PROFILES, BODY_INFO, SAMPLE_RATE, DEFAULT_DURATION_SEC


def get_profile(name: str) -> dict:
    """Get the full sound profile for a celestial body."""
    profile = PLANET_PROFILES.get(name)
    info = BODY_INFO.get(name)
    if profile is None:
        raise KeyError(f"Unknown body: {name}")
    return {**profile, **info} if info else profile


def list_bodies() -> list:
    """List all available body names."""
    return list(PLANET_PROFILES.keys())


def get_body_display_list() -> list[dict]:
    """Return list of {name, emoji, description, profile} for UI."""
    result = []
    for name in list_bodies():
        profile = get_profile(name)
        result.append({
            "name": name,
            "emoji": profile.get("emoji", "🪐"),
            "description": profile.get("description", ""),
            "profile": profile,
        })
    return result


def generate_body_sound(name: str, duration_sec: int = DEFAULT_DURATION_SEC, sample_rate: int = SAMPLE_RATE) -> np.ndarray:
    """Generate the ambient sound for a celestial body.

    Uses the per-planet unique synthesis algorithm. Returns float32 numpy array.
    """
    from sonification.planetary_ambient import generate_planet_ambient
    return generate_planet_ambient(name, duration_sec, sample_rate)
