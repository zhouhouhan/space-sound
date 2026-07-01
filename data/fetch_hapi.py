"""Generic HAPI protocol client for NASA CDAWeb.

HAPI (Heliophysics API) is a RESTful protocol for accessing time-series data.
See: https://github.com/hapi-server/data-specification

No API key required — all endpoints are public.
"""

import csv
import io

import requests

from config import HAPI_SERVER


def hapi_info(dataset_id: str, server: str = HAPI_SERVER) -> dict:
    """Retrieve dataset metadata (parameters, time range, sample rate)."""
    resp = requests.get(f"{server}/info", params={"id": dataset_id}, timeout=30)
    resp.raise_for_status()
    return resp.json()


def hapi_data(
    dataset_id: str,
    parameters: list,
    start: str,
    stop: str,
    server: str = HAPI_SERVER,
    timeout: int = 60,
) -> dict:
    """Fetch time-series data from HAPI server.

    Returns dict of {parameter_name: numpy_array}.
    The first parameter is always 'Time' (ISO strings).

    Example:
        data = hapi_data("OMNI2_H0_MRG1HR", ["Vp", "DST1800"], "2024-05-10", "2024-05-11")
        # data["Vp"] -> array of solar wind speeds
    """
    params = {
        "id": dataset_id,
        "parameters": ",".join(parameters),
        "start": start,
        "stop": stop,
        "format": "csv",
    }
    resp = requests.get(f"{server}/data", params=params, timeout=timeout)
    resp.raise_for_status()

    content = resp.text
    reader = csv.reader(io.StringIO(content))

    # Skip header / metadata lines (start with #)
    headers = None
    rows = []
    for row in reader:
        if not row or row[0].startswith("#"):
            if row and row[0].startswith("#") and "header" not in locals():
                # Try to get column names from last comment line
                pass
            continue
        if headers is None:
            headers = row
            continue
        rows.append(row)

    if not headers or not rows:
        raise ValueError(f"No data returned for {dataset_id} {start} to {stop}")

    # Parse columns into dict of numpy arrays
    import numpy as np

    result = {}
    for i, h in enumerate(headers):
        col = []
        for r in rows:
            if i < len(r) and r[i] not in ("", "NaN", "null"):
                try:
                    col.append(float(r[i]))
                except (ValueError, TypeError):
                    col.append(float("nan"))
            else:
                col.append(float("nan"))
        result[h] = np.array(col, dtype=np.float64)

    return result


def list_datasets(server: str = HAPI_SERVER) -> list:
    """List all available datasets from a HAPI server."""
    resp = requests.get(f"{server}/catalog", timeout=30)
    resp.raise_for_status()
    return resp.json()
