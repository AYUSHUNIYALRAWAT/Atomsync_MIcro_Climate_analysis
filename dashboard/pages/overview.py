import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.data_loader import find_column, load_dataset, load_report


st.title("AtmoSync overview")
st.caption("A filtered snapshot of shipment coverage, cargo conditions, and environmental exposure.")

containers, container_source = load_dataset("containers")
sensors, sensor_source = load_dataset("sensors")
weather, weather_source = load_dataset("weather")
prices, price_source = load_dataset("prices")
risk, risk_source = load_report("risk")

commodity_col = find_column(containers, ["commodity", "product", "crop"])
origin_col = find_column(containers, ["origin_city", "origin", "city"])
container_col = find_column(containers, ["container_id", "container"])

filters = st.columns([1, 1.4, 2])
if commodity_col:
    commodities = sorted(containers[commodity_col].dropna().astype(str).unique())
    selected_commodity = filters[0].selectbox("Commodity", ["All commodities"] + commodities, key="overview_commodity")
else:
    selected_commodity = "All commodities"
    filters[0].caption("Commodity filter unavailable")

filtered_containers = containers.copy()
if commodity_col and selected_commodity != "All commodities":
    filtered_containers = filtered_containers[filtered_containers[commodity_col].astype(str) == selected_commodity]

if origin_col:
    origins = sorted(filtered_containers[origin_col].dropna().astype(str).unique())
    selected_origin = filters[1].selectbox("Origin", ["All origins"] + origins, key="overview_origin")
else:
    selected_origin = "All origins"
    filters[1].caption("Origin filter unavailable")

if origin_col and selected_origin != "All origins":
    filtered_containers = filtered_containers[filtered_containers[origin_col].astype(str) == selected_origin]

selected_ids = set(filtered_containers[container_col].astype(str)) if container_col else set()
if not sensors.empty and "container_id" in sensors and selected_ids:
    sensor_view = sensors[sensors["container_id"].astype(str).isin(selected_ids)].copy()
else:
    sensor_view = sensors.copy()

temperature_col = find_column(sensor_view, ["temperature_c", "temperature", "temp_c", "temp"])
humidity_col = find_column(sensor_view, ["humidity_pct", "humidity", "relative_humidity", "humidity_percent"])
timestamp_col = find_column(sensor_view, ["event_timestamp_utc", "timestamp_utc", "timestamp", "event_time"])
status_col = find_column(sensor_view, ["sensor_status", "status"])

if temperature_col:
    temperatures = pd.to_numeric(sensor_view[temperature_col], errors="coerce")
else:
    temperatures = pd.Series(dtype=float)
if humidity_col:
    humidities = pd.to_numeric(sensor_view[humidity_col], errors="coerce")
else:
    humidities = pd.Series(dtype=float)

if status_col:
    latest_status = sensor_view.sort_values(timestamp_col)[status_col].astype(str).str.lower().eq("active").sum() if timestamp_col else sensor_view[status_col].astype(str).str.lower().eq("active").sum()
else:
    latest_status = 0

risk_view = risk[risk["container_id"].astype(str).isin(selected_ids)] if not risk.empty and "container_id" in risk and selected_ids else risk
high_risk_count = 0
if not risk_view.empty:
    category_col = find_column(risk_view, ["risk_category", "risk_level"])
    if category_col:
        high_risk_count = int(risk_view[category_col].astype(str).str.contains("high", case=False, na=False).sum())

st.markdown("#### Operations snapshot")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Containers in view", f"{len(filtered_containers):,}", f"of {len(containers):,} total")
k2.metric("Sensor observations", f"{len(sensor_view):,}", f"{latest_status:,} active status records" if status_col else "filtered records")
k3.metric("Average cargo temperature", f"{temperatures.mean():.1f} °C" if temperatures.notna().any() else "—")
k4.metric("Average cargo humidity", f"{humidities.mean():.0f}%" if humidities.notna().any() else "—", f"{high_risk_count} high risk" if not risk_view.empty else None)

st.caption(
    " · ".join(
        part for part in [
            f"Containers: {container_source.name}" if container_source else None,
            f"Sensors: {sensor_source.name}" if sensor_source else None,
            f"Weather: {weather_source.name}" if weather_source else None,
            f"Prices: {price_source.name}" if price_source else None,
        ] if part
    )
)

st.divider()
map_col, side_col = st.columns([1.45, 1])
with map_col:
    st.subheader("Shipment footprint")
    lat_col = find_column(filtered_containers, ["origin_latitude", "latitude"])
    lon_col = find_column(filtered_containers, ["origin_longitude", "longitude"])
    if lat_col and lon_col and not filtered_containers.empty:
        points = filtered_containers.copy()
        points[lat_col] = pd.to_numeric(points[lat_col], errors="coerce")
        points[lon_col] = pd.to_numeric(points[lon_col], errors="coerce")
        points = points.dropna(subset=[lat_col, lon_col])
        if not points.empty:
            fig = px.scatter_geo(
                points, lat=lat_col, lon=lon_col,
                color=commodity_col if commodity_col else None,
                hover_name=container_col if container_col else None,
                hover_data={c: True for c in [origin_col, "destination_market", "capacity_kg"] if c and c in points.columns},
            )
            fig.update_geos(
                scope="asia", center={"lat": 22, "lon": 80}, projection_type="mercator",
                showcountries=True, countrycolor="#38474d", showland=True, landcolor="#1c292e",
                showocean=True, oceancolor="#10171b", showcoastlines=True, coastlinecolor="#38474d",
                bgcolor="#12191e", lonaxis_range=[66, 99], lataxis_range=[5, 38],
            )
            fig.update_traces(marker={"size": 9, "opacity": .85, "line": {"width": 1, "color": "#dff7eb"}})
            fig.update_layout(height=390, margin={"l": 0, "r": 0, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8", legend_title_text="Commodity")
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Location coordinates are unavailable for these shipments.")
    else:
        st.info("The container dataset does not include shipment coordinates.")

with side_col:
    st.subheader("Fleet profile")
    if commodity_col and not filtered_containers.empty:
        mix = filtered_containers[commodity_col].fillna("Unknown").astype(str).value_counts().rename_axis("Commodity").reset_index(name="Containers")
        fig = px.pie(mix, names="Commodity", values="Containers", hole=.68, color_discrete_sequence=["#72d6b1", "#4c9c89", "#387266", "#d1aa69", "#718993"])
        fig.update_layout(height=260, margin={"l": 0, "r": 0, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8", legend={"orientation": "h", "y": -0.15})
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Commodity details are unavailable.")

    weather_location_col = find_column(weather, ["location_name", "city", "location"])
    weather_temp_col = find_column(weather, ["temperature_2m_c", "temperature_c", "temperature"])
    weather_humidity_col = find_column(weather, ["relative_humidity_2m_pct", "humidity_pct", "relative_humidity"])
    weather_view = weather.copy()
    if selected_origin != "All origins" and weather_location_col:
        weather_view = weather_view[weather_view[weather_location_col].astype(str) == selected_origin]
    if weather_temp_col:
        outside_temp = pd.to_numeric(weather_view[weather_temp_col], errors="coerce").mean()
        st.metric("Average outside temperature", f"{outside_temp:.1f} °C" if pd.notna(outside_temp) else "—")
    if weather_humidity_col:
        outside_humidity = pd.to_numeric(weather_view[weather_humidity_col], errors="coerce").mean()
        st.metric("Average outside humidity", f"{outside_humidity:.0f}%" if pd.notna(outside_humidity) else "—")

st.divider()
trend_col, risk_col = st.columns([1.4, 1])
with trend_col:
    st.subheader("Cargo temperature trend")
    if timestamp_col and temperature_col and not sensor_view.empty:
        trend = sensor_view[[timestamp_col, temperature_col]].copy()
        trend[timestamp_col] = pd.to_datetime(trend[timestamp_col], errors="coerce", utc=True)
        trend[temperature_col] = pd.to_numeric(trend[temperature_col], errors="coerce")
        trend = trend.dropna().set_index(timestamp_col).sort_index()
        trend = trend[[temperature_col]].resample("1h").mean().dropna()
        if not trend.empty:
            fig = px.line(trend.reset_index(), x=timestamp_col, y=temperature_col, labels={timestamp_col: "Time (UTC)", temperature_col: "Temperature (°C)"})
            fig.update_traces(line={"color": "#72d6b1", "width": 2.5}, fill="tozeroy", fillcolor="rgba(114,214,177,.08)")
            fig.update_layout(height=310, margin={"l": 8, "r": 8, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8", hovermode="x unified", xaxis={"showgrid": False, "title": ""}, yaxis={"gridcolor": "#27343a", "title": "°C"})
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("No timestamped temperature readings are available.")
    else:
        st.info("Sensor timestamps or temperature values are unavailable.")

with risk_col:
    st.subheader("Risk distribution")
    if not risk_view.empty:
        category_col = find_column(risk_view, ["risk_category", "risk_level"])
        if category_col:
            distribution = risk_view[category_col].fillna("Unclassified").astype(str).value_counts().rename_axis("Risk level").reset_index(name="Containers")
            fig = px.bar(distribution, x="Containers", y="Risk level", orientation="h", color="Risk level", color_discrete_map={"High Risk": "#fa857c", "Medium Risk": "#f2bd72", "Low Risk": "#73d4ae", "Low": "#73d4ae"})
            fig.update_layout(height=310, margin={"l": 8, "r": 8, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8", showlegend=False, xaxis={"showgrid": False, "title": "Containers"}, yaxis={"showgrid": False, "title": ""})
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Risk categories are not available in the model output.")
    else:
        st.info("No risk report is available for this selection yet.")

st.subheader("Shipment register")
register_cols = [c for c in [container_col, "shipment_id", commodity_col, origin_col, "destination_market", "capacity_kg", "deployment_date"] if c and c in filtered_containers.columns]
if register_cols:
    st.dataframe(filtered_containers[register_cols], use_container_width=True, hide_index=True, height=300)
else:
    st.info("Container details are not available.")

source_type_col = find_column(sensors, ["source_type"])
if source_type_col and sensors[source_type_col].astype(str).str.contains("synthetic|placeholder", case=False, na=False).any():
    st.caption("Some project sensor or weather records are synthetic placeholders. Check dataset source notes before treating them as live telemetry.")
