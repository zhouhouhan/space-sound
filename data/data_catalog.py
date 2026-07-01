"""Data catalog — register available NASA/ESA datasets with metadata."""

from config import DATASETS


def get_catalog() -> dict:
    """Return full dataset catalog."""
    return dict(DATASETS)


def get_dataset(dataset_id: str) -> dict:
    """Look up a dataset by ID."""
    return DATASETS.get(dataset_id)


def list_available_datasets() -> list:
    """List all dataset IDs in the catalog."""
    return list(DATASETS.keys())


def suggest_date_range(dataset_id: str) -> tuple:
    """Suggest a default date range for the given dataset."""
    ds = get_dataset(dataset_id)
    if ds:
        return ds.get("start"), None
    return None, None
