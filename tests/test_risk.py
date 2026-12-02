import pandas as pd

from models.risk_scoring import (
    calculate_risk,
    classify_risk
)


def test_high_risk_classification():

    result = classify_risk(80)

    assert result == "High Risk"


def test_medium_risk_classification():

    result = classify_risk(50)

    assert result == "Medium Risk"


def test_low_risk_classification():

    result = classify_risk(20)

    assert result == "Low Risk"


def test_high_temperature_risk():

    row = pd.Series({
        "temperature": 10,
        "humidity": 75
    })

    score = calculate_risk(row)

    assert score >= 50


def test_high_humidity_risk():

    row = pd.Series({
        "temperature": 5,
        "humidity": 95
    })

    score = calculate_risk(row)

    assert score >= 30


def test_combined_environmental_risk():

    row = pd.Series({
        "temperature": 10,
        "humidity": 95
    })

    score = calculate_risk(row)

    assert score >= 80