
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "AtmoSync_Raw_Dataset"
OUTPUT_DIR = BASE_DIR / "reports" / "project_reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SENSOR_FILE = DATA_DIR / "sensor_events_raw.csv"
CONTAINER_FILE = DATA_DIR / "containers_raw.csv"

# Illustrative thresholds only.
# Actual thresholds must be validated for each commodity.
MAX_TEMPERATURE = 8
MAX_HUMIDITY = 80


def calculate_spoilage_risk():

    print("\nLoading sensor and container data...")

    if not SENSOR_FILE.exists():
        raise FileNotFoundError(f"Missing file: {SENSOR_FILE}")

    if not CONTAINER_FILE.exists():
        raise FileNotFoundError(f"Missing file: {CONTAINER_FILE}")

    sensors = pd.read_csv(SENSOR_FILE)
    containers = pd.read_csv(CONTAINER_FILE)

    required_sensor_columns = [
        "event_id",
        "container_id",
        "temperature_c",
        "humidity_pct",
        "vibration_g"
    ]

    missing = [
        col for col in required_sensor_columns
        if col not in sensors.columns
    ]

    if missing:
        raise ValueError(f"Missing sensor columns: {missing}")

    if "container_id" not in containers.columns:
        raise ValueError("Container dataset needs container_id.")

    # Convert sensor measurements to numeric
    numeric_columns = [
        "temperature_c",
        "humidity_pct",
        "vibration_g"
    ]

    for column in numeric_columns:
        sensors[column] = pd.to_numeric(
            sensors[column], errors="coerce"
        )

    # Aggregate readings for every container
    risk_data = sensors.groupby("container_id").agg(
        average_temperature=("temperature_c", "mean"),
        maximum_temperature=("temperature_c", "max"),
        minimum_temperature=("temperature_c", "min"),
        average_humidity=("humidity_pct", "mean"),
        maximum_humidity=("humidity_pct", "max"),
        average_vibration=("vibration_g", "mean"),
        maximum_vibration=("vibration_g", "max"),
        reading_count=("event_id", "count")
    ).reset_index()

    # Merge container information
    risk_data = risk_data.merge(
        containers,
        on="container_id",
        how="left"
    )

    # Temperature risk score (0-50)
    risk_data["temperature_score"] = (
        (
            risk_data["maximum_temperature"]
            - MAX_TEMPERATURE
        ).clip(lower=0, upper=10) * 5
    )

    # Humidity risk score (0-30)
    risk_data["humidity_score"] = (
        (
            risk_data["maximum_humidity"]
            - MAX_HUMIDITY
        ).clip(lower=0, upper=20) * 1.5
    )

    # Average temperature risk score (0-20)
    risk_data["average_temp_score"] = (
        (
            risk_data["average_temperature"] - 5
        ).clip(lower=0, upper=10) * 2
    )

    # Overall environmental risk score
    risk_data["spoilage_risk_score"] = (
        risk_data["temperature_score"]
        + risk_data["humidity_score"]
        + risk_data["average_temp_score"]
    ).clip(lower=0, upper=100)

    # Classify risk
    def classify_risk(score):

        if pd.isna(score):
            return "Insufficient Data"

        if score <= 30:
            return "Low"

        elif score <= 60:
            return "Medium"

        return "High"

    risk_data["risk_category"] = (
        risk_data["spoilage_risk_score"].apply(classify_risk)
    )

    # Sort by highest risk
    risk_data = risk_data.sort_values(
        by="spoilage_risk_score",
        ascending=False,
        na_position="last"
    )

    # Save full report
    report_path = OUTPUT_DIR / "container_spoilage_risk.csv"

    risk_data.to_csv(
        report_path,
        index=False
    )

    print("\n" + "=" * 55)
    print("ATMOSYNC SPOILAGE RISK ANALYSIS")
    print("=" * 55)

    print("\nHighest Risk Containers:")

    print(
        risk_data[
            [
                "container_id",
                "average_temperature",
                "maximum_temperature",
                "maximum_humidity",
                "maximum_vibration",
                "spoilage_risk_score",
                "risk_category"
            ]
        ].head(10).to_string(index=False)
    )

    print("\nRisk Distribution:")

    print(
        risk_data["risk_category"].value_counts(
            dropna=False
        ).to_string()
    )

    print(f"\nReport saved: {report_path}")

    print("\n[SUCCESS] Spoilage risk analysis completed.")

    return {
        "containers_analyzed": len(risk_data),
        "risk_distribution": (
            risk_data["risk_category"]
            .value_counts()
            .to_dict()
        ),
        "report_path": str(report_path)
    }


def run():

    print("\n[SPOILAGE RISK] Starting...")

    results = calculate_spoilage_risk()

    print("[SPOILAGE RISK] Stage completed.")

    return results


if __name__ == "__main__":
    run()
