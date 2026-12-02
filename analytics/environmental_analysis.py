
import pandas as pd
from pathlib import Path


# ==========================================
# ATMOSYNC PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "AtmoSync_Raw_Dataset"

OUTPUT_DIR = BASE_DIR / "reports" / "project_reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# ENVIRONMENTAL THRESHOLDS
# ==========================================

# These are the project's current illustrative warning
# thresholds. Validate them for each commodity and storage
# condition before using them for operational decisions.

MAX_TEMPERATURE = 8
MAX_HUMIDITY = 80


# ==========================================
# HELPER: CHECK REQUIRED COLUMNS
# ==========================================

def check_columns(df, required_columns, dataset_name):

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"{dataset_name} is missing required columns: {missing}"
        )


# ==========================================
# ENVIRONMENTAL ANALYSIS
# ==========================================

def environmental_analysis():

    print("\n" + "=" * 60)
    print("       ATMOSYNC ENVIRONMENTAL ANALYSIS")
    print("=" * 60)

    sensor_file = DATA_DIR / "sensor_events_raw.csv"
    weather_file = DATA_DIR / "weather_raw.csv"

    # STEP 1: CHECK FILES

    if not sensor_file.exists():
        raise FileNotFoundError(
            f"Sensor dataset not found: {sensor_file}"
        )

    if not weather_file.exists():
        raise FileNotFoundError(
            f"Weather dataset not found: {weather_file}"
        )

    # STEP 2: LOAD DATASETS

    print("\nLoading environmental datasets...")

    sensors = pd.read_csv(sensor_file)
    weather = pd.read_csv(weather_file)

    print("[OK] Sensor dataset loaded:", sensors.shape)
    print("[OK] Weather dataset loaded:", weather.shape)

    # STEP 3: VALIDATE COLUMNS

    check_columns(
        sensors,
        [
            "container_id",
            "event_timestamp_utc",
            "temperature_c",
            "humidity_pct",
            "vibration_g"
        ],
        "Sensor dataset"
    )

    check_columns(
        weather,
        [
            "location_name",
            "timestamp_utc",
            "temperature_2m_c",
            "relative_humidity_2m_pct",
            "precipitation_mm",
            "wind_speed_10m_kmh"
        ],
        "Weather dataset"
    )

    # STEP 4: CONVERT TIMESTAMPS

    sensors["event_timestamp_utc"] = pd.to_datetime(
        sensors["event_timestamp_utc"],
        errors="coerce",
        utc=True
    )

    weather["timestamp_utc"] = pd.to_datetime(
        weather["timestamp_utc"],
        errors="coerce",
        utc=True
    )

    # STEP 5: CONVERT NUMERIC COLUMNS

    sensor_numeric = [
        "temperature_c",
        "humidity_pct",
        "vibration_g"
    ]

    weather_numeric = [
        "temperature_2m_c",
        "relative_humidity_2m_pct",
        "precipitation_mm",
        "wind_speed_10m_kmh"
    ]

    for column in sensor_numeric:
        sensors[column] = pd.to_numeric(
            sensors[column],
            errors="coerce"
        )

    for column in weather_numeric:
        weather[column] = pd.to_numeric(
            weather[column],
            errors="coerce"
        )

    # ======================================
    # SENSOR ENVIRONMENTAL ANALYSIS
    # ======================================

    print("\nAnalyzing container sensor conditions...")

    sensor_summary = sensors.groupby(
        "container_id"
    ).agg(
        average_temperature=("temperature_c", "mean"),
        maximum_temperature=("temperature_c", "max"),
        minimum_temperature=("temperature_c", "min"),
        average_humidity=("humidity_pct", "mean"),
        maximum_humidity=("humidity_pct", "max"),
        average_vibration=("vibration_g", "mean"),
        maximum_vibration=("vibration_g", "max"),
        total_sensor_records=("container_id", "size")
    ).reset_index()

    # Temperature warning

    sensor_summary["high_temperature"] = (
        sensor_summary["maximum_temperature"] > MAX_TEMPERATURE
    )

    # Humidity warning

    sensor_summary["high_humidity"] = (
        sensor_summary["maximum_humidity"] > MAX_HUMIDITY
    )

    # Overall environmental status

    sensor_summary["environment_status"] = "Normal"

    warning_condition = (
        sensor_summary["high_temperature"] |
        sensor_summary["high_humidity"]
    )

    sensor_summary.loc[
        warning_condition,
        "environment_status"
    ] = "Warning"

    # ======================================
    # WEATHER ANALYSIS BY LOCATION
    # ======================================

    print("\nAnalyzing weather conditions by location...")

    weather_summary = weather.groupby(
        "location_name"
    ).agg(
        average_temperature=(
            "temperature_2m_c", "mean"
        ),
        maximum_temperature=(
            "temperature_2m_c", "max"
        ),
        average_humidity=(
            "relative_humidity_2m_pct", "mean"
        ),
        average_rainfall=(
            "precipitation_mm", "mean"
        ),
        average_wind_speed=(
            "wind_speed_10m_kmh", "mean"
        ),
        total_weather_records=(
            "location_name", "size"
        )
    ).reset_index()

    # ======================================
    # SAVE ANALYSIS REPORTS
    # ======================================

    sensor_output = (
        OUTPUT_DIR / "environmental_sensor_analysis.csv"
    )

    weather_output = (
        OUTPUT_DIR / "weather_location_analysis.csv"
    )

    sensor_summary.to_csv(
        sensor_output,
        index=False
    )

    weather_summary.to_csv(
        weather_output,
        index=False
    )

    # ======================================
    # DISPLAY SUMMARY
    # ======================================

    warning_count = int(
        (sensor_summary["environment_status"] == "Warning").sum()
    )

    normal_count = int(
        (sensor_summary["environment_status"] == "Normal").sum()
    )

    print("\n" + "=" * 60)
    print("       ENVIRONMENTAL ANALYSIS SUMMARY")
    print("=" * 60)

    print("Total containers analyzed:", len(sensor_summary))
    print("Normal containers:", normal_count)
    print("Warning containers:", warning_count)

    print("\nTotal weather locations:", len(weather_summary))

    print("\nSensor analysis preview:")
    print(sensor_summary.head())

    print("\nWeather analysis preview:")
    print(weather_summary.head())

    print("\nGenerated reports:")
    print(sensor_output)
    print(weather_output)

    print("\n[SUCCESS] Environmental analysis completed.")

    return {
        "containers_analyzed": len(sensor_summary),
        "normal_containers": normal_count,
        "warning_containers": warning_count,
        "weather_locations": len(weather_summary),
        "sensor_report": sensor_output,
        "weather_report": weather_output
    }


# ==========================================
# MAIN CONTROLLER INTEGRATION
# ==========================================

def run():

    print("\n[ENVIRONMENTAL ANALYSIS] Starting...")

    results = environmental_analysis()

    print("[ENVIRONMENTAL ANALYSIS] Stage completed.")

    return results


# ==========================================
# DIRECT EXECUTION
# ==========================================

if __name__ == "__main__":
    run()
