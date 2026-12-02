
import pandas as pd
from pathlib import Path

# ============================================
# ATMOSYNC - DATA INGESTION PIPELINE
# ============================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "AtmoSync_Raw_Dataset"

DATASETS = {
    "containers": "containers_raw.csv",
    "sensor_events": "sensor_events_raw.csv",
    "weather": "weather_raw.csv",
    "commodity_market_prices": "commodity_market_prices_raw.csv",
    "market_routes": "market_routes_raw.csv"
}


# ============================================
# 1. DATASET LOADING
# ============================================

def ingest_dataset(dataset_name, filename):

    file_path = RAW_DIR / filename

    print(f"\nProcessing: {filename}")

    if not file_path.exists():
        print(f"[ERROR] File not found: {filename}")
        return None

    try:

        df = pd.read_csv(file_path)

        if df.empty:
            print(f"[WARNING] Dataset is empty: {filename}")
            return None

        print("[OK] Successfully loaded")
        print("Records:", len(df))
        print("Columns:", len(df.columns))
        print("Available columns:", list(df.columns))

        return df

    except Exception as error:

        print(f"[ERROR] Loading {filename}: {error}")
        return None


# ============================================
# 2. INGEST ALL DATASETS
# ============================================

def run_ingestion():

    print("\n========================================")
    print("     ATMOSYNC DATA INGESTION")
    print("========================================")

    datasets = {}

    for name, filename in DATASETS.items():

        df = ingest_dataset(name, filename)

        if df is not None:
            datasets[name] = df

    return datasets


# ============================================
# 3. INGESTION SUMMARY
# ============================================

def ingestion_summary(datasets):

    print("\n========================================")
    print("          INGESTION SUMMARY")
    print("========================================")

    for name, df in datasets.items():

        print(f"[OK] {name}: {len(df)} records")

    missing = [
        filename
        for filename in DATASETS.values()
        if not (RAW_DIR / filename).exists()
    ]

    if missing:

        print("\nMissing datasets:")

        for filename in missing:
            print("-", filename)

    print("\nSuccessfully loaded:",
          len(datasets), "out of", len(DATASETS))

    print("Project directory:", BASE_DIR)
    print("Raw data directory:", RAW_DIR)

    return datasets


# ============================================
# 4. STANDARD RUN FUNCTION
# ============================================

def run():

    print("\n[INGESTION] Starting data ingestion...")

    datasets = run_ingestion()

    ingestion_summary(datasets)

    if not datasets:
        raise RuntimeError(
            "No datasets could be loaded."
        )

    print("\n[SUCCESS] Ingestion completed.")

    return datasets


# ============================================
# 5. STANDALONE EXECUTION
# ============================================

def main():

    return run()


if __name__ == "__main__":

    main()
