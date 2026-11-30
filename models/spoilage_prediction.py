
import sys
import joblib
import pandas as pd

from pathlib import Path

from model_utils import (
    load_csv,
    prepare_sensor_features,
    get_historical_labels,
    create_demo_labels,
    train_spoilage_model,
    predict_spoilage
)


# ==================================================
# PROJECT DIRECTORIES
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATHS = [
    PROJECT_ROOT / "AtmoSync_Raw_Dataset" /
    "processed" / "sensor_events_processed.csv",

    PROJECT_ROOT / "AtmoSync_Raw_Dataset" /
    "sensor_events_raw.csv"
]

MODEL_DIR = PROJECT_ROOT / "models"

OUTPUT_DIR = PROJECT_ROOT / "outputs"

MODEL_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# ==================================================
# LOAD SENSOR DATA
# ==================================================

def load_sensor_data():

    for dataset_path in DATASET_PATHS:

        if dataset_path.exists():

            print(
                f"\nLoading: {dataset_path.name}"
            )

            df = load_csv(dataset_path)

            print("\nAvailable columns:")
            print(df.columns.tolist())

            return df

    raise FileNotFoundError(
        "Sensor dataset not found. "
        "Check AtmoSync_Raw_Dataset folder."
    )


# ==================================================
# MAIN PREDICTION PIPELINE
# ==================================================

def run_spoilage_prediction():

    print("\n====================================")
    print(" ATMOSYNC SPOILAGE PREDICTION")
    print("====================================")

    print("\nStarting Spoilage Prediction Model...")

    # STEP 1: Load dataset

    sensor_df = load_sensor_data()

    # STEP 2: Feature engineering

    print("\nPreparing sensor features...")

    features = prepare_sensor_features(
        sensor_df
    )

    if features.empty:

        raise ValueError(
            "No valid sensor records found."
        )

    print(
        "Valid records:",
        len(features)
    )

    # STEP 3: Historical labels

    print("\nChecking historical labels...")

    labels = get_historical_labels(
        sensor_df,
        features.index
    )

    if labels is not None:

        label_source = "Historical labels"

        print(
            "Historical spoilage labels found."
        )

    else:

        label_source = "Simulated proxy labels"

        print(
            "No historical labels found."
        )

        print(
            "Generating illustrative proxy labels "
            "for demonstration."
        )

        labels = create_demo_labels(
            features
        )

    # STEP 4: Check label distribution

    print("\nLabel distribution:")

    print(
        labels.value_counts().sort_index()
    )

    if labels.nunique() != 2:

        raise ValueError(
            "Only one class found. "
            "Cannot train a binary classifier."
        )

    # STEP 5: Train model

    print("\nTraining Random Forest model...")

    model = train_spoilage_model(
        features,
        labels
    )

    # STEP 6: Generate predictions

    print("\nGenerating predictions...")

    results = predict_spoilage(
        model,
        features
    )

    # STEP 7: Combine results

    final_results = pd.concat(
        [
            features[
                ["temperature", "humidity"]
            ],
            results
        ],
        axis=1
    )

    # STEP 8: Save model

    model_path = (
        MODEL_DIR / "spoilage_model.pkl"
    )

    joblib.dump(
        {
            "model": model,
            "label_source": label_source,
            "feature_columns": features.columns.tolist()
        },
        model_path
    )

    # STEP 9: Save predictions

    output_path = (
        OUTPUT_DIR / "spoilage_predictions.csv"
    )

    final_results.to_csv(
        output_path,
        index=True
    )

    # STEP 10: Display output

    print("\n====================================")
    print(" SPOILAGE PREDICTION RESULTS")
    print("====================================")

    print("Label source:", label_source)

    print("\nPrediction results:")

    print(
        final_results.head(15).to_string()
    )

    print("\nRisk distribution:")

    print(
        final_results["risk_level"].value_counts()
    )

    print(
        "\nTotal records:",
        len(final_results)
    )

    print(
        "Predicted spoilage:",
        int(
            final_results["predicted_spoilage"].sum()
        )
    )

    print(
        "Predicted safe:",
        int(
            (final_results["predicted_spoilage"] == 0).sum()
        )
    )

    print("\nSaved model:", model_path)

    print("Saved predictions:", output_path)

    print("\n====================================")
    print(" PREDICTION COMPLETED")
    print("====================================")

    if label_source == "Simulated proxy labels":

        print(
            "\nWARNING: Results are based on simulated "
            "proxy labels, not verified spoilage data. "
            "Metrics must not be interpreted as "
            "real-world predictive performance."
        )


# ==================================================
# EXECUTION
# ==================================================

if __name__ == "__main__":

    try:

        run_spoilage_prediction()

    except Exception as error:

        print("\nERROR:", error)

        sys.exit(1)
