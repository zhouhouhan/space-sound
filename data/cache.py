"""Local file cache for NASA data fetches."""

import hashlib
import json
import time
from pathlib import Path

import numpy as np

from config import CACHE_DIR, CACHE_TTL_HOURS


def _cache_path(dataset_id: str, params: list, start: str, stop: str) -> Path:
    """Generate deterministic cache file path."""
    key = f"{dataset_id}_{'_'.join(sorted(params))}_{start}_{stop}"
    hash_digest = hashlib.md5(key.encode()).hexdigest()
    return CACHE_DIR / f"{hash_digest}.npz"


def load(dataset_id: str, params: list, start: str, stop: str, ttl_hours: int = CACHE_TTL_HOURS):
    """Load cached data if fresh, else return None."""
    path = _cache_path(dataset_id, params, start, stop)
    if not path.exists():
        return None
    age_hours = (time.time() - path.stat().st_mtime) / 3600
    if age_hours > ttl_hours:
        return None
    loaded = np.load(path)
    return {key: loaded[key] for key in loaded}


def save(dataset_id: str, params: list, start: str, stop: str, data: dict):
    """Save data dict (str -> np.ndarray) to cache."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = _cache_path(dataset_id, params, start, stop)
    np.savez_compressed(path, **data)
    return path


def save_metadata(dataset_id: str, params: list, start: str, stop: str, meta: dict):
    """Save fetch metadata (e.g., status, row count) alongside data."""
    path = _cache_path(dataset_id, params, start, stop)
    meta_path = path.with_suffix(".meta.json")
    meta_path.write_text(json.dumps(meta, indent=2))
