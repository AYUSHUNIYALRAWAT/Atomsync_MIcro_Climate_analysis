
import pandas as pd
import numpy as np

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)


# ==================================================
# LOAD CSV FILE
# ==================================================

def load_csv(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    df = pd.read_csv(file_path)

    if df.empty:
        raise ValueError(
            f"Dataset is empty: {file_path}"
        )

    print(f"Loaded dataset: {file_path.name}")
    print(f"Records: {len(df)}")

    return df


# ==================================================
# NORMALIZE COLUMN NAMES
# ==================================================

def normalize_columns(df):

    df = df.copy()

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    return df


# ==================================================
# COLUMN DETECTION
# ==================================================

TEMPERATURE_ALIASES = [
    "temperature",
    "temp",
    "temperature_c",
    "temp_c",
    "avg_temperature",
    "average_temperature",
    "mean_temperature",
    "temperature_avg"
]

HUMIDITY_ALIASES = [
    "humidity",
    "relative_humidity",
    "humidity_pct",
    "relative_humidity_2m_pct",
    "humidity_percent",
    "avg_humidity",
    "average_humidity",
    "mean_humidity"
]

LABEL_ALIASES = [
    "spoilage",
    "spoilage_label",
    "is_spoiled",
    "spoilage_status",
    "spoiled",
    "target",
    "spoilage_risk_label"
]


def find_column(df, aliases):

    for column in aliases:

        if column in df.columns:
            return column

    return None


# ==================================================
# PREPARE SENSOR FEATURES
# ==================================================

def prepare_sensor_features(sensor_df):

    sensor_df = normalize_columns(sensor_df)

    temperature_col = find_column(
        sensor_df,
        TEMPERATURE_ALIASES
    )

    humidity_col = find_column(
        sensor_df,
        HUMIDITY_ALIASES
    )

    if temperature_col is None or humidity_col is None:

        raise ValueError(
            "Temperature and humidity columns are required.\n"
            f"Available columns: {sensor_df.columns.tolist()}"
        )

    features = pd.DataFrame(
        index=sensor_df.index
    )

    features["temperature"] = pd.to_numeric(
        sensor_df[temperature_col],
        errors="coerce"
    )

    features["humidity"] = pd.to_numeric(
        sensor_df[humidity_col],
        errors="coerce"
    )

    # Remove physically invalid humidity readings.
    invalid_humidity = (
        (features["humidity"] < 0) |
        (features["humidity"] > 100)
    )

    invalid_count = int(invalid_humidity.sum())

    if invalid_count > 0:

        print(
            f"Removing {invalid_count} records "
            "with invalid humidity readings."
        )

        features.loc[
            invalid_humidity,
            "humidity"
        ] = np.nan

    # Remove non-finite values.
    features = features.replace(
        [np.inf, -np.inf],
        np.nan
    )

    # Remove records with missing required readings.
    features = features.dropna(
        subset=[
            "temperature",
            "humidity"
        ]
    )

    # Additional model features.
    features["temperature_squared"] = (
        features["temperature"] ** 2
    )

    features["humidity_squared"] = (
        features["humidity"] ** 2
    )

    features["temperature_humidity"] = (
        features["temperature"] *
        features["humidity"]
    )

    print(
        "Valid feature records:",
        len(features)
    )

    return features


# ==================================================
# HISTORICAL SPOILAGE LABELS
# ==================================================

def get_historical_labels(sensor_df, feature_index):

    sensor_df = normalize_columns(sensor_df)

    label_col = find_column(
        sensor_df,
        LABEL_ALIASES
    )

    if label_col is None:
        return None

    labels = sensor_df.loc[
        feature_index,
        label_col
    ].copy()

    if labels.dtype == "object":

        mapping = {
            "spoiled": 1,
            "yes": 1,
            "true": 1,
            "1": 1,
            "high": 1,
            "not_spoiled": 0,
            "not spoiled": 0,
            "fresh": 0,
            "no": 0,
            "false": 0,
            "0": 0,
            "low": 0
        }

        labels = (
            labels.astype(str)
            .str.strip()
            .str.lower()
            .map(mapping)
        )

    labels = pd.to_numeric(
        labels,
        errors="coerce"
    )

    if labels.isna().any():
        return None

    if not set(labels.unique()).issubset({0, 1}):
        return None

    return labels.astype(int)


# ==================================================
# DEMONSTRATION LABEL GENERATION
# ==================================================

def create_demo_labels(features):

    """
    Creates illustrative proxy labels.

    These are NOT historical spoilage observations.
    Thresholds are demonstration assumptions only.
    """

    temperature = features["temperature"]
    humidity = features["humidity"]

    labels = (
        (temperature >= 12) |
        (
            (temperature >= 10) &
            (humidity >= 85)
        )
    ).astype(int)

    return labels


# ==================================================
# TRAIN RANDOM FOREST MODEL
# ==================================================

def train_spoilage_model(features, labels):

    if len(features) < 5:

        raise ValueError(
            "At least 5 valid records are required."
        )

    if labels.nunique() != 2:

        raise ValueError(
            "Both spoilage and non-spoilage classes "
            "are required for training."
        )

    class_counts = labels.value_counts()

    if class_counts.min() < 2:

        raise ValueError(
            "Each class needs at least 2 records "
            "for stratified train-test splitting."
        )

    X_train, X_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=0.20,
        random_state=42,
        stratify=labels
    )

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        random_state=42,
        class_weight="balanced"
    )

    model.fit(
        X_train,
        y_train
    )

    predictions = model.predict(X_test)

    print("\n========== MODEL EVALUATION ==========")

    print(
        "Accuracy:",
        round(
            accuracy_score(y_test, predictions),
            4
        )
    )

    print(
        "Precision:",
        round(
            precision_score(
                y_test,
                predictions,
                zero_division=0
            ),
            4
        )
    )

    print(
        "Recall:",
        round(
            recall_score(
                y_test,
                predictions,
                zero_division=0
            ),
            4
        )
    )

    print(
        "F1 Score:",
        round(
            f1_score(
                y_test,
                predictions,
                zero_division=0
            ),
            4
        )
    )

    print("\nConfusion Matrix:")

    print(
        confusion_matrix(
            y_test,
            predictions
        )
    )

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    return model


# ==================================================
# SPOILAGE PREDICTION
# ==================================================

def predict_spoilage(model, features):

    probabilities = model.predict_proba(
        features
    )[:, 1]

    predictions = model.predict(
        features
    )

    results = pd.DataFrame(
        {
            "predicted_spoilage": predictions,
            "spoilage_probability": probabilities
        },
        index=features.index
    )

    def classify_risk(probability):

        if probability < 0.30:
            return "Low"

        elif probability < 0.70:
            return "Medium"

        return "High"

    results["risk_level"] = (
        results["spoilage_probability"]
        .apply(classify_risk)
    )

    return results
