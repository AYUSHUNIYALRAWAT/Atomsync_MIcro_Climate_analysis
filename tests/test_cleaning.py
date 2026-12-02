import pandas as pd

from data_engineering.data_cleaning import (
    standardize_column_names,
    clean_dataset
)


def test_standardize_column_names():

    data = pd.DataFrame({
        "Container ID": [101, 102],
        "Temperature C": [5, 8],
        "Humidity Level": [70, 85]
    })

    result = standardize_column_names(data)

    expected_columns = [
        "container_id",
        "temperature_c",
        "humidity_level"
    ]

    assert list(result.columns) == expected_columns


def test_clean_dataset_removes_duplicates():

    data = pd.DataFrame({
        "container_id": [101, 101, 102],
        "temperature": [5, 5, 8],
        "humidity": [70, 70, 85]
    })

    result = clean_dataset(data)

    assert len(result) == 2

    assert not result.duplicated().any()


def test_clean_dataset_strips_whitespace():

    data = pd.DataFrame({
        "container_id": [" C101 ", " C102 "],
        "market": [" Mumbai ", " Delhi "]
    })

    result = clean_dataset(data)

    assert result["container_id"].iloc[0] == "C101"

    assert result["market"].iloc[0] == "Mumbai"


def test_clean_dataset_preserves_valid_data():

    data = pd.DataFrame({
        "temperature": [5, 8, 10],
        "humidity": [70, 80, 90]
    })

    result = clean_dataset(data)

    assert len(result) == 3

    assert "temperature" in result.columns

    assert "humidity" in result.columns