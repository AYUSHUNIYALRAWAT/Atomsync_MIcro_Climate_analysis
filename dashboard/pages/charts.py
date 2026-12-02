import pandas as pd
import streamlit as st

from dashboard.components.data_loader import load_dataset, find_column


st.title("📈 Climate and Market Charts")
st.markdown("Explore sensor conditions and commodity prices in the available project data.")

sensors, sensor_source = load_dataset("sensors")
prices, price_source = load_dataset("prices")

if sensors.empty:
    st.warning("Sensor dataset not available.")
else:
    st.caption(f"Sensor data: {sensor_source.name} · {len(sensors):,} readings")
    st.subheader("Container sensor readings")

    sensor_columns = [
        ("Temperature (°C)", find_column(sensors, ["temperature_c", "temperature", "temp"])),
        ("Humidity (%)", find_column(sensors, ["humidity_pct", "humidity", "relative_humidity"])),
        ("Vibration (g)", find_column(sensors, ["vibration_g", "vibration", "vibration_level"])),
    ]
    available = [(label, col) for label, col in sensor_columns if col]

    if not available:
        st.warning("No temperature, humidity, or vibration columns were found in the sensor data.")
    else:
        metric_cols = st.columns(len(available))
        for metric_col, (label, column) in zip(metric_cols, available):
            values = pd.to_numeric(sensors[column], errors="coerce").dropna()
            metric_col.metric(f"Average {label}", f"{values.mean():.2f}" if not values.empty else "N/A")

        selected_label = st.selectbox("Sensor measure", [label for label, _ in available])
        selected_column = dict(available)[selected_label]
        series = pd.to_numeric(sensors[selected_column], errors="coerce").dropna()
        if series.empty:
            st.info("No numeric readings are available for this measure.")
        else:
            st.line_chart(series.reset_index(drop=True).rename(selected_label))

if prices.empty:
    st.warning("Market price dataset not available.")
else:
    st.divider()
    st.caption(f"Market data: {price_source.name} · {len(prices):,} records")
    st.subheader("Average commodity price by market")

    commodity_col = find_column(prices, ["commodity", "commodity_name", "product", "crop"])
    market_col = find_column(prices, ["market_name", "market", "city"])
    price_col = find_column(prices, ["modal_price_inr_per_kg", "modal_price_inr_per_quintal", "price"])

    if not commodity_col or not market_col or not price_col:
        st.warning("Could not identify commodity, market, and price columns in the market data.")
    else:
        chart_data = prices[[commodity_col, market_col, price_col]].copy()
        chart_data[price_col] = pd.to_numeric(chart_data[price_col], errors="coerce")
        chart_data = chart_data.dropna(subset=[commodity_col, market_col, price_col])
        if chart_data.empty:
            st.info("No numeric market prices are available.")
        else:
            commodity = st.selectbox("Commodity", sorted(chart_data[commodity_col].astype(str).unique()))
            selected = chart_data[chart_data[commodity_col].astype(str) == commodity]
            comparison = selected.groupby(market_col)[price_col].mean().sort_values(ascending=False)
            unit = "INR/kg" if "per_kg" in price_col else "INR/quintal"
            st.bar_chart(comparison.rename(f"Average price ({unit})"))
            st.dataframe(comparison.rename(f"Average price ({unit})").reset_index(), use_container_width=True, hide_index=True)
