
"""
AtmoSync: Micro-Climate Arbitrage Analytics
Central Project Execution Controller

Run:
    python main.py
"""

import sys
import importlib
import subprocess
import traceback
from pathlib import Path


# ==================================================
# PROJECT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(BASE_DIR))

PROJECT_NAME = "AtmoSync: Micro-Climate Arbitrage Analytics"

RAW_DIR = BASE_DIR / "AtmoSync_Raw_Dataset"

REQUIRED_FOLDERS = [
    "analytics",
    "AtmoSync_Raw_Dataset",
    "data_engineering",
    "database",
    "ingestion",
    "models",
    "dashboard",
    "reports",
    "tests",
]

REQUIRED_DATASETS = [
    "containers_raw.csv",
    "sensor_events_raw.csv",
    "weather_raw.csv",
    "commodity_market_prices_raw.csv",
    "market_routes_raw.csv",
]


# ==================================================
# EXECUTION PIPELINE
# ==================================================

PIPELINE = [
    ("Data Ingestion", "ingestion.ingestion_pipeline"),

    ("Data Engineering", "data_engineering.etl_pipeline"),

    ("Environmental Analysis", "analytics.environmental_analysis"),

    ("Exploratory Analysis", "analytics.exploratory_analysis"),

    ("Market Analysis", "analytics.market_analysis"),

    ("Spoilage Risk Analysis", "analytics.spoilage_risk"),

    ("Rerouting Analysis", "analytics.rerouting_analysis"),

    ("Risk Scoring", "models.risk_scoring"),

    ("Spoilage Prediction", "models.spoilage_prediction"),
]


# ==================================================
# PROJECT BANNER
# ==================================================

def display_banner():

    print("\n" + "=" * 65)
    print(PROJECT_NAME.center(65))
    print("=" * 65)

    print("\nProject Type:")
    print("Data Engineering + Data Analytics + Machine Learning")

    print("\nMain Objectives:")
    print("- Monitor container environmental conditions")
    print("- Analyze temperature and humidity")
    print("- Identify potential spoilage risks")
    print("- Compare agricultural commodity markets")
    print("- Support shipment rerouting decisions")

    print("\n" + "=" * 65)


# ==================================================
# PROJECT STRUCTURE VALIDATION
# ==================================================

def validate_project():

    print("\nPROJECT STRUCTURE CHECK")
    print("-" * 55)

    errors = []

    for folder in REQUIRED_FOLDERS:

        path = BASE_DIR / folder

        if path.is_dir():
            print(f"[OK] {folder}/")
        else:
            print(f"[MISSING] {folder}/")
            errors.append(folder)

    print("\nDATASET AVAILABILITY CHECK")
    print("-" * 55)

    for dataset in REQUIRED_DATASETS:

        path = RAW_DIR / dataset

        if path.is_file():
            print(f"[OK] {dataset}")
        else:
            print(f"[MISSING] {dataset}")
            errors.append(dataset)

    if errors:

        raise RuntimeError(
            "Project validation failed: " + ", ".join(errors)
        )

    print("\nAll project folders and datasets are available.")


# ==================================================
# MODULE EXECUTION
# ==================================================

def execute_module(stage, module_name):

    print("\n" + "=" * 65)
    print(f"EXECUTING: {stage}")
    print("=" * 65)

    module = importlib.import_module(module_name)

    if not hasattr(module, "run"):

        raise AttributeError(
            f"{module_name} does not contain a run() function."
        )

    function = getattr(module, "run")

    if not callable(function):

        raise TypeError(
            f"run in {module_name} is not callable."
        )

    result = function()

    print(f"\n[SUCCESS] {stage} completed.")

    return result


# ==================================================
# COMPLETE PIPELINE
# ==================================================

def run_pipeline():

    print("\nSTARTING ATMoSYNC DATA PIPELINE")

    completed = []

    for stage, module_name in PIPELINE:

        execute_module(stage, module_name)

        completed.append(stage)

    return completed


# ==================================================
# TESTING
# ==================================================

def run_tests():

    print("\nRUNNING PROJECT TESTS")
    print("-" * 55)

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(BASE_DIR / "tests"),
            "-v",
        ],
        cwd=str(BASE_DIR),
    )

    if result.returncode != 0:

        print("[WARNING] Some tests failed.")

        return False

    print("[SUCCESS] All tests passed.")

    return True


# ==================================================
# DASHBOARD LAUNCH
# ==================================================

def launch_dashboard():

    dashboard_path = BASE_DIR / "dashboard" / "app.py"

    print("\nLAUNCHING ATMoSYNC DASHBOARD")
    print("-" * 55)

    if not dashboard_path.is_file():

        raise FileNotFoundError(
            "dashboard/app.py was not found."
        )

    print("[OK] Dashboard application found.")

    print("[INFO] Starting Streamlit...")
    print("[INFO] Dashboard URL: http://localhost:8501")

    subprocess.run(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(dashboard_path),
            "--server.headless=false",
        ],
        cwd=str(BASE_DIR),
        check=True,
    )


# ==================================================
# EXECUTION SUMMARY
# ==================================================

def execution_summary(completed, tests_passed):

    print("\n")
    print("=" * 65)
    print("ATMoSYNC EXECUTION SUMMARY")
    print("=" * 65)

    for stage in completed:

        print(f"[SUCCESS] {stage}")

    if tests_passed:

        print("[SUCCESS] Project tests")

    else:

        print("[WARNING] Project tests require attention.")

    print("\nPipeline stages completed:", len(completed))

    print("=" * 65)


# ==================================================
# MAIN APPLICATION
# ==================================================

def main():

    display_banner()

    completed = []

    try:

        print("\n[1] VALIDATING PROJECT")

        validate_project()

        print("\n[2] EXECUTING PROJECT MODULES")

        completed = run_pipeline()

        print("\n[3] RUNNING TESTS")

        tests_passed = run_tests()

        print("\n[4] EXECUTION SUMMARY")

        execution_summary(completed, tests_passed)

        print("\n[5] STARTING DASHBOARD")

        launch_dashboard()

        return 0

    except KeyboardInterrupt:

        print("\n[STOPPED] Application interrupted.")

        return 1

    except Exception as error:

        print("\n[APPLICATION ERROR]")
        print(f"{type(error).__name__}: {error}")

        traceback.print_exc()

        print("\nExecution stopped.")
        print("Fix the error before running the next stage.")

        return 1


# ==================================================
# APPLICATION ENTRY POINT
# ==================================================

if __name__ == "__main__":

    sys.exit(main())
