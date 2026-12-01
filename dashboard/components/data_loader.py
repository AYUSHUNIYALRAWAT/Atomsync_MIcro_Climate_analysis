from pathlib import Path
import pandas as pd
import streamlit as st


# Main project directory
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
        DATA_DIR / "containers_raw.csv"
    ],

    "sensors": [
        PROCESSED_DIR / "sensor_events_processed.csv",
        CURATED_DIR / "sensor_events_curated.csv",
        DATA_DIR / "sensor_events_raw.csv"
    ],

    "weather": [
        PROCESSED_DIR / "weather_processed.csv",
        CURATED_DIR / "weather_curated.csv",
        DATA_DIR / "weather_raw.csv"
    ],

    "prices": [
        PROCESSED_DIR / "commodity_market_prices_processed.csv",
        CURATED_DIR / "commodity_market_prices_curated.csv",
        DATA_DIR / "commodity_market_prices_raw.csv"
    ],

    "routes": [
        PROCESSED_DIR / "market_routes_processed.csv",
        CURATED_DIR / "market_routes_curated.csv",
        DATA_DIR / "market_routes_raw.csv"
    ]
}


REPORT_FILES = {
    "risk": [
        MODEL_DIR / "container_risk_scores.csv",
        CURATED_DIR / "container_risk_scores.csv",
        REPORT_DIR / "container_spoilage_risk.csv"
    ],

    "spoilage": [
        MODEL_DIR / "spoilage_predictions.csv",
        CURATED_DIR / "spoilage_predictions.csv"
    ],

    "eda": [
        REPORT_DIR / "eda_summary.csv"
    ],

    "rerouting": [
        REPORT_DIR / "rerouting_recommendations.csv"
    ]
}


@st.cache_data
def read_csv(file_path):

    return pd.read_csv(file_path)


def load_dataset(name):

    paths = DATA_FILES.get(name, [])

    for path in paths:

        if path.exists():

            try:
                return read_csv(str(path)), path

            except Exception as error:
                st.warning(f"Error reading {path.name}: {error}")

    return pd.DataFrame(), None


def load_report(name):

    paths = REPORT_FILES.get(name, [])

    for path in paths:

        if path.exists():

            try:
                return read_csv(str(path)), path

            except Exception as error:
                st.warning(f"Error reading {path.name}: {error}")

    return pd.DataFrame(), None


def find_column(data, possible_names):

    if data.empty:
        return None

    columns = {
        str(column).strip().lower(): column
        for column in data.columns
    }

    for name in possible_names:

        if name.lower() in columns:
            return columns[name.lower()]

    return None


def get_numeric(data, column):

    if column is None:
        return pd.Series(dtype=float)

    return pd.to_numeric(
        data[column],
        errors="coerce"
    ).dropna()
    