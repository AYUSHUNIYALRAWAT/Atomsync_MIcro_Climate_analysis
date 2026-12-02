
import sys
import joblib
import pandas as pd

from pathlib import Path

from .model_utils import (
    prepare_sensor_features,
    predict_spoilage
)


# ==================================================
# PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    PROJECT_ROOT /
    "models" /
    "spoilage_model.pkl"
)

OUTPUT_DIR = (
    PROJECT_ROOT /
    "outputs"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


DATASET_PATHS = [
    PROJECT_ROOT / "AtmoSync_Raw_Dataset" /
    "processed" / "sensor_events_processed.csv",

    PROJECT_ROOT / "AtmoSync_Raw_Dataset" /
    "sensor_events_raw.csv"
]


# ==================================================
# LOAD SENSOR DATA
# ==================================================

def load_sensor_data():

    for path in DATASET_PATHS:

        if path.exists():

            print(
                f"\nLoading sensor dataset: {path.name}"
            )

            df = pd.read_csv(path)

            if not df.empty:

                print(
                    "Dataset loaded:",
                    len(df),
                    "records"
                )

                return df

    raise FileNotFoundError(
        "Sensor dataset not found. "
        "Run the ingestion and ETL pipeline first."
    )


# ==================================================
# LOAD TRAINED MODEL
# ==================================================

def load_trained_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            "Trained spoilage model not found.\n"
            "Please execute models.risk_scoring first."
        )

    saved_data = joblib.load(
        MODEL_PATH
    )

    if isinstance(saved_data, dict):

        model = saved_data.get("model")

        if model is None:

            raise ValueError(
                "The saved model file does not contain "
                "a valid model."
            )

        feature_columns = saved_data.get(
            "feature_columns",
            None
        )

        label_source = saved_data.get(
            "label_source",
            "Unknown"
        )

    else:

        # Compatibility with a model saved directly.
        model = saved_data
        feature_columns = None
        label_source = "Unknown"

    print("\nTrained model loaded successfully.")

    print(
        "Training label source:",
        label_source
    )

    return model, feature_columns, label_source


# ==================================================
# GENERATE PREDICTIONS
# ==================================================

def generate_predictions():

    print("\n========================================")
    print("   ATMOSYNC FINAL SPOILAGE PREDICTION")
    print("========================================")

    # 1. Load data
    sensor_df = load_sensor_data()

    # 2. Prepare features
    print("\nPreparing sensor features...")

    features = prepare_sensor_features(
        sensor_df
    )

    if features.empty:

        raise ValueError(
            "No valid sensor features available."
        )

    # 3. Load existing trained model
    model, feature_columns, label_source = (
        load_trained_model()
    )

    # 4. Match model training columns
    if feature_columns is not None:

        missing_columns = [
            column
            for column in feature_columns
            if column not in features.columns
        ]

        if missing_columns:

            raise ValueError(
                "Missing model feature columns: "
                f"{missing_columns}"
            )

        features = features[
            feature_columns
        ]

    # 5. Generate predictions
    print("\nGenerating final predictions...")

    predictions = predict_spoilage(
        model,
        features
    )

    # 6. Combine results
    final_results = pd.concat(
        [
            features[
                [
                    "temperature",
                    "humidity"
                ]
            ],
            predictions
        ],
        axis=1
    )

    # 7. Save results
    output_path = (
        OUTPUT_DIR /
        "final_spoilage_predictions.csv"
    )

    final_results.to_csv(
        output_path,
        index=True
    )

    # 8. Display results
    print("\n========================================")
    print("       FINAL PREDICTION SUMMARY")
    print("========================================")

    print(
        "\nLabel source:",
        label_source
    )

    print(
        "\nTotal sensor records:",
        len(sensor_df)
    )

    print(
        "Valid prediction records:",
        len(final_results)
    )

    print(
        "\nRisk distribution:"
    )

    print(
        final_results[
            "risk_level"
        ].value_counts()
    )

    print(
        "\nPredicted spoilage records:",
        int(
            final_results[
                "predicted_spoilage"
            ].sum()
        )
    )

    print(
        "Predicted safe records:",
        int(
            (
                final_results[
                    "predicted_spoilage"
                ] == 0
            ).sum()
        )
    )

    print(
        "\nAverage spoilage probability:",
        round(
            final_results[
                "spoilage_probability"
            ].mean(),
            4
        )
    )

    print("\nSample predictions:")

    print(
        final_results.head(15).to_string()
    )

    print("\nPrediction file saved at:")

    print(output_path)

    print("\n========================================")
    print("FINAL PREDICTION COMPLETED")
    print("========================================")

    if label_source == "Simulated proxy labels":

        print(
            "\nNOTE: Predictions use a model trained "
            "on simulated proxy labels. They are "
            "demonstration outputs, not validated "
            "real-world spoilage predictions."
        )


# ==================================================
# MAIN CONTROLLER ENTRY POINT
# ==================================================

def run():

    generate_predictions()


# ==================================================
# DIRECT EXECUTION
# ==================================================

if __name__ == "__main__":

    try:

        run()

    except Exception as error:

        print("\nERROR:", error)

        sys.exit(1)
