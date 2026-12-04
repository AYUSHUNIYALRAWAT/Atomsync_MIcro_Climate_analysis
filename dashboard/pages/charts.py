import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.data_loader import find_column, load_dataset


st.title("Climate and market charts")
st.caption("Explore shipment sensor patterns and compare commodity prices across markets.")

sensors, sensor_source = load_dataset("sensors")
prices, price_source = load_dataset("prices")

PANEL = "#12191e"
MINT = "#72d6b1"
GRID = "#27343a"
TEXT = "#a8b5b8"


def style_figure(fig, height=340):
    fig.update_layout(
        height=height,
        margin={"l": 8, "r": 8, "t": 16, "b": 8},
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font_color=TEXT,
        legend_title_text="",
        hovermode="x unified",
        xaxis={"showgrid": False, "title": ""},
        yaxis={"gridcolor": GRID, "zerolinecolor": GRID},
    )
    return fig


# Sensor exploration
st.subheader("Shipment conditions")
if sensors.empty:
    st.info("Sensor dataset is not available.")
else:
    st.caption(f"Source: {sensor_source.name} · {len(sensors):,} readings")
    sensor_columns = [
        ("Temperature", "°C", find_column(sensors, ["temperature_c", "temperature", "temp"])),
        ("Humidity", "%", find_column(sensors, ["humidity_pct", "humidity", "relative_humidity"])),
        ("Vibration", "g", find_column(sensors, ["vibration_g", "vibration", "vibration_level"])),
    ]
    available = [(label, unit, column) for label, unit, column in sensor_columns if column]

    if not available:
        st.warning("No temperature, humidity, or vibration fields were found in the sensor data.")
    else:
        container_col = find_column(sensors, ["container_id", "container", "shipment_id"])
        timestamp_col = find_column(sensors, ["event_timestamp_utc", "timestamp_utc", "timestamp", "event_time"])
        control_cols = st.columns([1.15, 1.4, 1])
        selected_label = control_cols[0].selectbox("Measure", [item[0] for item in available], key="chart_sensor_measure")
        selected_unit, selected_column = next((unit, column) for label, unit, column in available if label == selected_label)

        if container_col:
            container_ids = sorted(sensors[container_col].dropna().astype(str).unique())
            selected_container = control_cols[1].selectbox(
                "Container", ["All containers"] + container_ids, key="chart_sensor_container"
            )
            sensor_view = sensors.copy()
            if selected_container != "All containers":
                sensor_view = sensor_view[sensor_view[container_col].astype(str) == selected_container]
        else:
            selected_container = "All containers"
            sensor_view = sensors.copy()
            control_cols[1].caption("Container field unavailable")

        aggregation = control_cols[2].selectbox("Time grouping", ["Hourly", "Daily"], key="chart_sensor_grouping")
        sensor_view = sensor_view.copy()
        sensor_view[selected_column] = pd.to_numeric(sensor_view[selected_column], errors="coerce")
        valid_values = sensor_view[selected_column].dropna()

        if valid_values.empty:
            st.info(f"No numeric {selected_label.lower()} readings are available for this selection.")
        else:
            avg, low, high = st.columns(3)
            avg.metric(f"Average {selected_label.lower()}", f"{valid_values.mean():.2f} {selected_unit}")
            low.metric("Lowest reading", f"{valid_values.min():.2f} {selected_unit}")
            high.metric("Highest reading", f"{valid_values.max():.2f} {selected_unit}")

            if timestamp_col:
                sensor_view[timestamp_col] = pd.to_datetime(sensor_view[timestamp_col], errors="coerce", utc=True)
                trend = sensor_view.dropna(subset=[timestamp_col, selected_column])
                trend = trend.set_index(timestamp_col).sort_index()
                if selected_container == "All containers":
                    # Average readings across containers at each time bucket for a legible fleet trend.
                    rule = "1h" if aggregation == "Hourly" else "1D"
                    trend = trend[[selected_column]].resample(rule).mean().dropna()
                else:
                    rule = "1h" if aggregation == "Hourly" else "1D"
                    trend = trend[[selected_column]].resample(rule).mean().dropna()

                if not trend.empty:
                    fig = px.line(
                        trend.reset_index(), x=timestamp_col, y=selected_column,
                        labels={timestamp_col: "Time (UTC)", selected_column: f"{selected_label} ({selected_unit})"},
                    )
                    fig.update_traces(line={"color": MINT, "width": 2.5}, fill="tozeroy", fillcolor="rgba(114,214,177,.08)")
                    style_figure(fig)
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
                else:
                    st.info("No readings with a usable timestamp are available for the trend.")
            else:
                trend = sensor_view[selected_column].dropna().reset_index(drop=True).rename(f"{selected_label} ({selected_unit})")
                st.line_chart(trend, height=340)

# Market exploration
st.divider()
st.subheader("Commodity prices by market")
if prices.empty:
    st.info("Market price dataset is not available.")
else:
    st.caption(f"Source: {price_source.name} · {len(prices):,} records")
    commodity_col = find_column(prices, ["commodity", "commodity_name", "product", "crop"])
    market_col = find_column(prices, ["market_name", "market", "city"])
    date_col = find_column(prices, ["price_date", "date", "timestamp"])
    price_col = find_column(prices, ["modal_price_inr_per_kg", "modal_price_inr_per_quintal", "price"])

    if not commodity_col or not market_col or not price_col:
        st.warning("Could not identify commodity, market, and price fields in the market data.")
    else:
        market_data = prices[[commodity_col, market_col, price_col] + ([date_col] if date_col else [])].copy()
        market_data[price_col] = pd.to_numeric(market_data[price_col], errors="coerce")
        market_data = market_data.dropna(subset=[commodity_col, market_col, price_col])
        market_data[commodity_col] = market_data[commodity_col].astype(str)
        market_data[market_col] = market_data[market_col].astype(str)
        if "per_quintal" in price_col:
            market_data[price_col] = market_data[price_col] / 100
            price_unit = "₹/kg"
        else:
            price_unit = "₹/kg" if "per_kg" in price_col else "₹ (source unit)"

        if market_data.empty:
            st.info("No numeric market prices are available.")
        else:
            market_controls = st.columns([1, 2])
            selected_commodity = market_controls[0].selectbox(
                "Commodity", sorted(market_data[commodity_col].unique()), key="chart_market_commodity"
            )
            selected_market_data = market_data[market_data[commodity_col] == selected_commodity].copy()

            if date_col:
                selected_market_data[date_col] = pd.to_datetime(selected_market_data[date_col], errors="coerce")
                selected_market_data = selected_market_data.dropna(subset=[date_col])
            market_names = sorted(selected_market_data[market_col].unique())
            default_markets = selected_market_data.groupby(market_col)[price_col].mean().nlargest(6).index.tolist()
            selected_markets = market_controls[1].multiselect(
                "Markets to compare", market_names, default=default_markets, key="chart_market_selection"
            )
            selected_market_data = selected_market_data[selected_market_data[market_col].isin(selected_markets)]

            if selected_market_data.empty:
                st.info("Choose at least one market to compare.")
            else:
                comparison = selected_market_data.groupby(market_col)[price_col].mean().sort_values(ascending=False)
                mean_price = selected_market_data[price_col].mean()
                best_market = comparison.index[-1]
                lowest_price = comparison.loc[best_market]
                highest_market = comparison.index[0]
                highest_price = comparison.iloc[0]
                k1, k2, k3 = st.columns(3)
                k1.metric("Average modal price", f"₹{mean_price:,.2f}/kg")
                k2.metric("Lowest average", f"₹{lowest_price:,.2f}/kg", best_market)
                k3.metric("Highest average", f"₹{highest_price:,.2f}/kg", highest_market)

                left, right = st.columns([1.35, 1])
                with left:
                    st.markdown("**Average price by market**")
                    bar_data = comparison.rename("Average price").rename_axis("Market").reset_index()
                    fig = px.bar(bar_data.sort_values("Average price"), x="Average price", y="Market", orientation="h", labels={"Average price": f"Average price ({price_unit})"})
                    fig.update_traces(marker_color=MINT, marker_line_width=0)
                    style_figure(fig, height=max(300, 38 * len(bar_data) + 75))
                    fig.update_layout(hovermode="closest", xaxis_title=f"Average price ({price_unit})", yaxis_title="")
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

                with right:
                    st.markdown("**Price movement over time**")
                    if date_col and selected_market_data[date_col].nunique() > 1:
                        daily = selected_market_data.groupby([date_col, market_col], as_index=False)[price_col].mean()
                        fig = px.line(daily, x=date_col, y=price_col, color=market_col, labels={date_col: "Date", price_col: f"Price ({price_unit})", market_col: "Market"})
                        fig.update_layout(legend={"orientation": "h", "y": -0.25, "x": 0})
                        style_figure(fig)
                        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
                    else:
                        st.info("Multiple dates are needed to show a price trend.")

                table = comparison.rename(f"Average price ({price_unit})").rename_axis("Market").reset_index()
                st.dataframe(table, use_container_width=True, hide_index=True)

st.caption("Market prices are displayed in ₹/kg when the source is per kilogram or per quintal. Confirm source notes before treating project records as live market quotes.")
