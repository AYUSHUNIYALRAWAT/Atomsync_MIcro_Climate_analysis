import streamlit as st
import pandas as pd

from dashboard.components.data_loader import (
    load_dataset,
    find_column
)


st.title("📦 Container Monitoring")


data, source = load_dataset("sensors")


if data.empty:

    st.error("Sensor dataset not available.")

    st.stop()


st.caption(f"Dataset: {source.name}")


# Container selection
container_col = find_column(
    data,
    ["container_id", "container", "shipment_id"]
)


if container_col:

    container_ids = sorted(
        data[container_col].dropna().astype(str).unique()
    )

    selected = st.selectbox(
        "Select Container",
        ["All Containers"] + container_ids
    )

    if selected != "All Containers":

        data = data[
            data[container_col].astype(str) == selected
        ]


# Identify sensor columns
temp_col = find_column(
    data,
    ["temperature", "temp", "temperature_c", "temp_c"]
)

humidity_col = find_column(
    data,
    ["humidity", "relative_humidity", "humidity_percent"]
)

vibration_col = find_column(
    data,
    ["vibration", "vibration_level", "vibration_g"]
)


st.header("Environmental Conditions")


col1, col2, col3 = st.columns(3)


if temp_col:

    temp = pd.to_numeric(data[temp_col], errors="coerce")

    col1.metric(
        "Average Temperature",
        f"{temp.mean():.2f} °C"
        if temp.notna().any() else "N/A"
    )


if humidity_col:

    humidity = pd.to_numeric(
        data[humidity_col],
        errors="coerce"
    )

    col2.metric(
        "Average Humidity",
        f"{humidity.mean():.2f}%"
        if humidity.notna().any() else "N/A"
    )


if vibration_col:

    vibration = pd.to_numeric(
        data[vibration_col],
        errors="coerce"
    )

    col3.metric(
        "Average Vibration",
        f"{vibration.mean():.2f}"
        if vibration.notna().any() else "N/A"
    )


st.divider()


# Temperature graph
if temp_col:

    st.subheader("Temperature Trend")

    st.line_chart(
        pd.to_numeric(
            data[temp_col],
            errors="coerce"
        ).reset_index(drop=True)
    )


# Humidity graph
if humidity_col:

    st.subheader("Humidity Trend")

    st.line_chart(
        pd.to_numeric(
            data[humidity_col],
            errors="coerce"
        ).reset_index(drop=True)
    )


# Vibration graph
if vibration_col:

    st.subheader("Vibration Trend")

    st.line_chart(
        pd.to_numeric(
            data[vibration_col],
            errors="coerce"
        ).reset_index(drop=True)
    )


st.divider()

st.subheader("Complete Sensor Records")

st.dataframe(
    data,
    use_container_width=True,
    hide_index=True
)