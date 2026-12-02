import streamlit as st
import pandas as pd

from dashboard.components.data_loader import (
    load_dataset,
    find_column
)


st.title("📊 AtmoSync Overview")


containers, _ = load_dataset("containers")
sensors, _ = load_dataset("sensors")
weather, _ = load_dataset("weather")
prices, _ = load_dataset("prices")


st.header("Dataset Statistics")


col1, col2, col3, col4 = st.columns(4)


col1.metric("Total Containers", len(containers))
col2.metric("Sensor Readings", len(sensors))
col3.metric("Weather Records", len(weather))
col4.metric("Market Records", len(prices))


st.divider()


st.header("Environmental Summary")


temperature_col = find_column(
    sensors,
    ["temperature", "temp", "temperature_c", "temp_c"]
)

humidity_col = find_column(
    sensors,
    ["humidity", "relative_humidity", "humidity_percent"]
)


col1, col2 = st.columns(2)


if temperature_col:

    temperature = pd.to_numeric(
        sensors[temperature_col],
        errors="coerce"
    )

    average = temperature.mean()

    col1.metric(
        "Average Temperature",
        f"{average:.2f} °C" if pd.notna(average) else "N/A"
    )


if humidity_col:

    humidity = pd.to_numeric(
        sensors[humidity_col],
        errors="coerce"
    )

    average = humidity.mean()

    col2.metric(
        "Average Humidity",
        f"{average:.2f}%" if pd.notna(average) else "N/A"
    )


st.divider()


st.header("Sensor Data Preview")


st.dataframe(
    sensors.head(20),
    use_container_width=True,
    hide_index=True
)