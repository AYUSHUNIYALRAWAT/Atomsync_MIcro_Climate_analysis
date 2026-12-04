import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.data_loader import find_column, load_dataset


st.title("Container monitoring")
st.caption("Inspect shipment conditions, follow sensor trends, and review the latest readings.")

data, source = load_dataset("sensors")
if data.empty:
    st.error("Sensor dataset is not available.")
    st.stop()

container_col = find_column(data, ["container_id", "container", "shipment_id"])
timestamp_col = find_column(data, ["event_timestamp_utc", "timestamp_utc", "timestamp", "event_time"])
status_col = find_column(data, ["sensor_status", "status"])
quality_col = find_column(data, ["sensor_quality_issue_flag", "quality_issue_flag", "data_quality_issue"])

measures = [
    ("Temperature", "°C", find_column(data, ["temperature_c", "temperature", "temp_c", "temp"])),
    ("Humidity", "%", find_column(data, ["humidity_pct", "humidity", "relative_humidity", "humidity_percent"])),
    ("Vibration", "g", find_column(data, ["vibration_g", "vibration", "vibration_level"])),
]
measures = [(label, unit, column) for label, unit, column in measures if column]

st.caption(f"Source: {source.name} · {len(data):,} total sensor records")

filters = st.columns([1.2, 1.1, 1])
if container_col:
    container_ids = sorted(data[container_col].dropna().astype(str).unique())
    selected_container = filters[0].selectbox(
        "Container", ["All containers"] + container_ids, key="monitor_container"
    )
    if selected_container != "All containers":
        data = data[data[container_col].astype(str) == selected_container].copy()
else:
    selected_container = "All containers"
    filters[0].caption("Container field unavailable")

if measures:
    selected_label = filters[1].selectbox("Trend measure", [item[0] for item in measures], key="monitor_measure")
    selected_unit, selected_column = next((unit, col) for label, unit, col in measures if label == selected_label)
else:
    selected_label, selected_unit, selected_column = None, "", None
    filters[1].caption("Sensor measure unavailable")

grouping = filters[2].selectbox("Time grouping", ["Hourly", "Daily"], key="monitor_grouping")

if timestamp_col:
    data[timestamp_col] = pd.to_datetime(data[timestamp_col], errors="coerce", utc=True)
    data = data.sort_values(timestamp_col)

# Summary cards show the current sensor state and observed range for each measure.
if measures:
    st.subheader("Environmental conditions")
    cards = st.columns(len(measures) + (1 if status_col else 0) + (1 if quality_col else 0))
    for i, (label, unit, column) in enumerate(measures):
        values = pd.to_numeric(data[column], errors="coerce").dropna()
        latest = values.iloc[-1] if not values.empty else None
        previous = values.iloc[-2] if len(values) > 1 else None
        delta = (
            f"{latest - previous:+.2f} {unit} vs prior reading"
            if selected_container != "All containers" and latest is not None and previous is not None
            else None
        )
        cards[i].metric(
            f"Latest {label.lower()}",
            f"{latest:.2f} {unit}" if latest is not None else "—",
            delta,
        )
    card_index = len(measures)
    if status_col:
        statuses = data[status_col].dropna().astype(str)
        current_status = statuses.iloc[-1] if not statuses.empty else "Unknown"
        cards[card_index].metric("Latest sensor status", current_status.title())
        card_index += 1
    if quality_col:
        quality_flags = data[quality_col].fillna(False).astype(str).str.lower().isin(["true", "1", "yes"])
        cards[card_index].metric("Flagged quality records", f"{int(quality_flags.sum()):,}")

    # Show the fleet average for all containers or the selected container trend.
    st.subheader(f"{selected_label} trend" if selected_label else "Sensor trend")
    if selected_column:
        chart_data = data.copy()
        chart_data[selected_column] = pd.to_numeric(chart_data[selected_column], errors="coerce")
        if timestamp_col:
            chart_data = chart_data.dropna(subset=[timestamp_col, selected_column]).set_index(timestamp_col).sort_index()
            rule = "1h" if grouping == "Hourly" else "1D"
            chart_data = chart_data[[selected_column]].resample(rule).mean().dropna()
            if not chart_data.empty:
                fig = px.line(
                    chart_data.reset_index(), x=timestamp_col, y=selected_column,
                    labels={timestamp_col: "Time (UTC)", selected_column: f"{selected_label} ({selected_unit})"},
                )
                fig.update_traces(line={"color": "#72d6b1", "width": 2.5}, fill="tozeroy", fillcolor="rgba(114,214,177,.08)")
                fig.update_layout(
                    height=350, margin={"l": 8, "r": 8, "t": 10, "b": 8},
                    paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8",
                    hovermode="x unified", xaxis={"showgrid": False, "title": ""},
                    yaxis={"gridcolor": "#27343a", "title": f"{selected_label} ({selected_unit})"},
                )
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.info("No readings with usable timestamps are available for this selection.")
        else:
            series = chart_data[selected_column].dropna().reset_index(drop=True).rename(f"{selected_label} ({selected_unit})")
            if not series.empty:
                st.line_chart(series, height=350)
            else:
                st.info("No numeric readings are available for this selection.")

st.divider()
left, right = st.columns([1.35, 1])
with left:
    st.subheader("Latest sensor readings")
    if timestamp_col:
        recent = data.sort_values(timestamp_col, ascending=False).head(100)
    else:
        recent = data.tail(100)
    st.dataframe(recent, use_container_width=True, hide_index=True, height=360)
with right:
    st.subheader("Reading summary")
    if measures:
        summary_rows = []
        for label, unit, column in measures:
            values = pd.to_numeric(data[column], errors="coerce").dropna()
            summary_rows.append({
                "Measure": label,
                "Average": f"{values.mean():.2f} {unit}" if not values.empty else "—",
                "Minimum": f"{values.min():.2f} {unit}" if not values.empty else "—",
                "Maximum": f"{values.max():.2f} {unit}" if not values.empty else "—",
                "Readings": f"{len(values):,}",
            })
        st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)
    st.markdown(
        "<div style='background:#12191e;border:1px solid #26333a;border-radius:12px;padding:1rem;color:#9caaae;font-size:.85rem'>"
        "Sensor values summarize the selected records. Use your commodity handling limits and validated alert rules when interpreting readings."
        "</div>",
        unsafe_allow_html=True,
    )

csv = data.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download filtered readings",
    data=csv,
    file_name="atmosync_sensor_readings.csv",
    mime="text/csv",
)
