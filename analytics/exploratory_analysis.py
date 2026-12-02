
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "AtmoSync_Raw_Dataset"
OUTPUT_DIR = BASE_DIR / "reports" / "project_reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

FILES = {
    "containers": "containers_raw.csv",
    "sensors": "sensor_events_raw.csv",
    "weather": "weather_raw.csv",
    "market_prices": "commodity_market_prices_raw.csv",
    "routes": "market_routes_raw.csv"
}


def load_datasets():
    datasets = {}

    print("\nLoading datasets for exploratory analysis...")

    for name, filename in FILES.items():
        path = DATA_DIR / filename

        if not path.exists():
            raise FileNotFoundError(
                f"Required dataset is missing: {path}"
            )

        datasets[name] = pd.read_csv(path)
        print(f"[OK] {name}: {datasets[name].shape}")

    return datasets


def perform_eda():

    datasets = load_datasets()
    summary = []

    for name, df in datasets.items():

        print(f"\n{'=' * 50}")
        print(f"DATASET: {name.upper()}")
        print("=" * 50)

        print("\nShape:", df.shape)
        print("\nColumns:")
        print(df.columns.tolist())

        print("\nData Types:")
        print(df.dtypes)

        print("\nMissing Values:")
        print(df.isnull().sum())

        print("\nDuplicate Rows:", df.duplicated().sum())

        print("\nStatistical Summary:")
        print(df.describe(include="all").to_string())

        summary.append({
            "dataset": name,
            "rows": len(df),
            "columns": len(df.columns),
            "missing_values": int(df.isnull().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum())
        })

    report = pd.DataFrame(summary)

    report_path = OUTPUT_DIR / "eda_summary.csv"

    report.to_csv(report_path, index=False)

    print("\n" + "=" * 50)
    print("EXPLORATORY ANALYSIS SUMMARY")
    print("=" * 50)

    print(report.to_string(index=False))

    print(f"\n[OK] EDA report saved: {report_path}")

    return {
        "datasets_analyzed": len(datasets),
        "total_rows": int(report["rows"].sum()),
        "report_path": str(report_path)
    }


def run():
    print("\n[EXPLORATORY ANALYSIS] Starting...")

    results = perform_eda()

    print("\n[SUCCESS] Exploratory analysis completed.")
    print("[EXPLORATORY ANALYSIS] Stage completed.")

    return results


if __name__ == "__main__":
    run()
