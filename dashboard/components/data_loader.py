"""Shared dataset and report loading helpers for the Streamlit dashboard."""

from pathlib import Path
import re
from typing import Iterable

import pandas as pd
import streamlit as st


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "AtmoSync_Raw_Dataset"
PROCESSED_DIR = DATA_DIR / "processed"
CURATED_DIR = DATA_DIR / "curated"
REPORT_DIR = BASE_DIR / "reports" / "project_reports"
MODEL_DIR = BASE_DIR / "models"


DATA_FILES = {
    "containers": [
        PROCESSED_DIR / "containers_processed.csv",
        CURATED_DIR / "containers_curated.csv",
        DATA_DIR / "containers_raw.csv",
    ],
    "sensors": [
        PROCESSED_DIR / "sensor_events_processed.csv",
        CURATED_DIR / "sensor_events_curated.csv",
        DATA_DIR / "sensor_events_raw.csv",
    ],
    "weather": [
        PROCESSED_DIR / "weather_processed.csv",
        CURATED_DIR / "weather_curated.csv",
        DATA_DIR / "weather_raw.csv",
    ],
    "prices": [
        PROCESSED_DIR / "commodity_market_prices_processed.csv",
        CURATED_DIR / "commodity_market_prices_curated.csv",
        DATA_DIR / "commodity_market_prices_raw.csv",
    ],
    "routes": [
        PROCESSED_DIR / "market_routes_processed.csv",
        CURATED_DIR / "market_routes_curated.csv",
        DATA_DIR / "market_routes_raw.csv",
    ],
}

REPORT_FILES = {
    "risk": [
        MODEL_DIR / "container_risk_scores.csv",
        CURATED_DIR / "container_risk_scores.csv",
        REPORT_DIR / "container_spoilage_risk.csv",
    ],
    "spoilage": [
        MODEL_DIR / "spoilage_predictions.csv",
        CURATED_DIR / "spoilage_predictions.csv",
    ],
    "eda": [REPORT_DIR / "eda_summary.csv"],
    "rerouting": [REPORT_DIR / "rerouting_recommendations.csv"],
}


@st.cache_data(show_spinner=False)
def read_csv(file_path: str, modified_ns: int, file_size: int) -> pd.DataFrame:
    """Read a CSV, caching by path and file version so regenerated reports refresh."""
    # The file metadata arguments intentionally participate in Streamlit's cache key.
    _ = modified_ns, file_size
    return pd.read_csv(file_path)


def _load_first_available(paths: Iterable[Path], kind: str) -> tuple[pd.DataFrame, Path | None]:
    for path in paths:
        if not path.is_file():
            continue
        try:
            stat = path.stat()
            frame = read_csv(str(path.resolve()), stat.st_mtime_ns, stat.st_size)
            return frame, path
        except Exception as error:
            st.warning(f"Could not read {kind} file {path.name}: {error}")
    return pd.DataFrame(), None


def load_dataset(name: str) -> tuple[pd.DataFrame, Path | None]:
    """Load the first available processed, curated, or raw dataset."""
    return _load_first_available(DATA_FILES.get(name, []), "dataset")


def load_report(name: str) -> tuple[pd.DataFrame, Path | None]:
    """Load the first available model or analytics report."""
    return _load_first_available(REPORT_FILES.get(name, []), "report")


def _normalize_column_name(value: object) -> str:
    normalized = str(value).strip().casefold()
    return re.sub(r"[\s\-]+", "_", normalized)


def find_column(data: pd.DataFrame, possible_names: Iterable[str]) -> str | None:
    """Find a column case-insensitively, accepting spaces or hyphens as underscores."""
    if data.empty or len(data.columns) == 0:
        return None

    columns = {_normalize_column_name(column): column for column in data.columns}
    for name in possible_names:
        match = columns.get(_normalize_column_name(name))
        if match is not None:
            return match
    return None


def get_numeric(data: pd.DataFrame, column: str | None) -> pd.Series:
    """Return the non-null numeric values for a column, or an empty series."""
    if column is None or column not in data.columns:
        return pd.Series(dtype="float64")
    return pd.to_numeric(data[column], errors="coerce").dropna()
