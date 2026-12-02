
import sys
import joblib
import pandas as pd

from pathlib import Path

# Package-relative import
from .model_utils import (
    prepare_sensor_features,
    get_historical_labels,
    create_demo_labels,
    train_spoilage_model,
    predict_spoilage
)


# ==================================================
# PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATHS = [
    PROJECT_ROOT / "AtmoSync_Raw_Dataset" / "processed" /
    "sensor_events_processed.csv",

    PROJECT_ROOT / "AtmoSync_Raw_Dataset" /
    "sensor_events_raw.csv"
]

MODEL_DIR = PROJECT_ROOT / "models"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==================================================
# LOAD SENSOR DATA
# ==================================================

def load_sensor_data():

    for path in DATASET_PATHS:

        if path.exists():

            print(f"\nLoading dataset: {path.name}")

            df = pd.read_csv(path)

            if df.empty:

                print(
                    "Dataset is empty. Trying next file."
                )

                continue

            print("Dataset loaded successfully.")
            print("Rows:", len(df))
            print("Columns:", df.columns.tolist())

            return df

    raise FileNotFoundError(
        "No sensor dataset found!\n"
        "Please check your AtmoSync_Raw_Dataset folder."
    )


# ==================================================
# MAIN SPOILAGE PREDICTION PIPELINE
# ==================================================

def run_spoilage_prediction():

    print("\n====================================")
    print("   ATMOSYNC SPOILAGE PREDICTION")
    print("====================================")

    print("\nStarting Spoilage Prediction Model...")

    # 1. Load dataset
    sensor_df = load_sensor_data()

    # 2. Prepare features
    print("\nPreparing sensor features...")

    features = prepare_sensor_features(
        sensor_df
    )

    if features.empty:

        raise ValueError(
            "No valid temperature and humidity records found."
        )

    print(
        "Valid sensor records:",
        len(features)
    )

    # 3. Check historical labels
    print("\nChecking historical spoilage labels...")

    labels = get_historical_labels(
        sensor_df,
        features.index
    )

    if labels is not None:

        print(
            "Historical spoilage labels found."
        )

        label_source = "Historical labels"

    else:

        print(
            "WARNING: No usable historical spoilage labels found."
        )

        print(
            "Creating illustrative simulated proxy labels "
            "for demonstration only."
        )

        labels = create_demo_labels(
            features
        )

        label_source = "Simulated proxy labels"

    # Align feature and label indices.
    labels = labels.reindex(features.index)

    valid_labels = labels.notna()

    features = features.loc[valid_labels]
    labels = labels.loc[valid_labels].astype(int)

    if features.empty:

        raise ValueError(
            "No matching feature and label records available."
        )

    # 4. Check class distribution
    print("\nTraining label distribution:")

    print(
        labels.value_counts()
        .sort_index()
        .rename(
            index={
                0: "No spoilage",
                1: "Spoilage"
            }
        )
    )

    if labels.nunique() < 2:

        raise ValueError(
            "The dataset has only one spoilage class. "
            "A binary classifier cannot be trained. "
            "Check the data and demonstration assumptions."
        )

    # 5. Train model
    print("\nTraining Random Forest model...")

    model = train_spoilage_model(
        features,
        labels
    )

    # 6. Generate predictions
    print("\nGenerating spoilage predictions...")

    results = predict_spoilage(
        model,
        features
    )

    # 7. Add sensor readings
    final_results = pd.concat(
        [
            features[
                [
                    "temperature",
                    "humidity"
                ]
            ],
            results
        ],
        axis=1
    )

    # 8. Save model
    model_path = MODEL_DIR / "spoilage_model.pkl"

    joblib.dump(
        {
            "model": model,
            "label_source": label_source,
            "feature_columns": features.columns.tolist()
        },
        model_path
    )

    # 9. Save prediction output
    output_path = OUTPUT_DIR / "spoilage_predictions.csv"

    final_results.to_csv(
        output_path,
        index=True
    )

    # 10. Display results
    print("\n====================================")
    print("       SPOILAGE PREDICTION RESULTS")
    print("====================================")

    print("Label source:", label_source)

    print(
        final_results.head(15).to_string()
    )

    print("\nRisk Distribution:")

    print(
        final_results["risk_level"].value_counts()
    )

    print("\nTotal records:", len(final_results))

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

    print("\nModel saved at:")
    print(model_path)

    print("\nPredictions saved at:")
    print(output_path)

    print("\n====================================")
    print("SPOILAGE PREDICTION COMPLETED")
    print("====================================")

    if label_source == "Simulated proxy labels":

        print(
            "\nIMPORTANT: This model was trained using "
            "simulated proxy labels. Its predictions and "
            "evaluation metrics are not validated real-world "
            "spoilage predictions."
        )


# ==================================================
# MAIN CONTROLLER ENTRY POINT
# ==================================================

def run():

    run_spoilage_prediction()


# ==================================================
# DIRECT EXECUTION
# ==================================================

if __name__ == "__main__":

    try:

        run()

    except Exception as error:

        print("\nERROR:", error)

        sys.exit(1)
