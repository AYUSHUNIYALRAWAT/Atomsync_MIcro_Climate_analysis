import pandas as pd

from data_engineering.data_validation import validate_dataset


def test_validate_valid_dataset():

    data = pd.DataFrame({
        "container_id": [101, 102, 103],
        "temperature": [5, 7, 8],
        "humidity": [70, 80, 85]
    })

    result = validate_dataset(data, "Containers")

    assert result["dataset"] == "Containers"

    assert result["rows"] == 3

    assert result["columns"] == 3

    assert result["status"] != "FAILED"


def test_validate_detects_duplicates():

    data = pd.DataFrame({
        "container_id": [101, 101, 102],
        "temperature": [5, 5, 8]
    })

    result = validate_dataset(data, "Containers")

    assert result["duplicates"] == 1


def test_validate_detects_missing_values():

    data = pd.DataFrame({
        "container_id": [101, 102, 103],
        "temperature": [5, None, 8],
        "humidity": [70, 80, None]
    })

    result = validate_dataset(data, "Sensor Data")

    assert result["missing_cells"] == 2


def test_validate_empty_dataset():

    data = pd.DataFrame()

    result = validate_dataset(data, "Empty Dataset")

    assert result["status"] == "FAILED"

    assert result["rows"] == 0


def test_validate_returns_required_fields():

    data = pd.DataFrame({
        "container_id": [101, 102],
        "temperature": [5, 8]
    })

    result = validate_dataset(data, "Containers")

    required_fields = [
        "dataset",
        "rows",
        "columns",
        "duplicates",
        "missing_cells",
        "status",
        "errors",
        "warnings"
    ]

    for field in required_fields:

        assert field in result