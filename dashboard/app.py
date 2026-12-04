import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Make the project package available when this file is launched directly with
# `python3 dashboard/app.py` as well as through `streamlit run`.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.data_loader import load_dataset, load_report


st.set_page_config(
    page_title="AtmoSync | Climate Operations",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root { --canvas:#0b0f12; --panel:#12191e; --line:#26333a; --muted:#8b9aa2; --text:#edf4f3; --mint:#72d6b1; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background:var(--canvas); color:var(--text); }
    [data-testid="stHeader"] { background:transparent; }
    [data-testid="stSidebar"] { background:#151a20; border-right:1px solid #242c32; }
    [data-testid="stSidebar"] > div { padding-top:1.2rem; }
    .block-container { max-width:1440px; padding-top:1.15rem; padding-bottom:2.5rem; }
    h1,h2,h3 { font-family:'Manrope',sans-serif; letter-spacing:-.035em; color:#f3f7f6; }
    h1 { font-size:2.05rem !important; margin-bottom:.15rem !important; }
    h2 { font-size:1.18rem !important; }
    p, .stCaption { color:#9caaae; }
    [data-testid="stMetric"] { background:var(--panel); border:1px solid var(--line); padding:1rem 1.1rem; border-radius:13px; min-height:105px; }
    [data-testid="stMetricLabel"] { color:#98a6aa; font-size:.8rem; }
    [data-testid="stMetricValue"] { color:#f3f7f6; font-family:'Manrope',sans-serif; font-weight:700; }
    [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] { gap:1rem; }
    div[data-testid="stPlotlyChart"] { background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:.35rem; }
    div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
    .brand { font:800 1.16rem 'Manrope',sans-serif; letter-spacing:-.04em; color:#f5fbf8; padding:.25rem 0 .1rem; }
    .brand span { color:var(--mint); }
    .eyebrow { color:#8b9a9e; text-transform:uppercase; letter-spacing:.13em; font-size:.68rem; font-weight:700; margin-top:.35rem; }
    .section-label { color:#9ca9ad; font-size:.76rem; font-weight:700; text-transform:uppercase; letter-spacing:.11em; margin:1.1rem 0 .55rem; }
    .status-pill { display:inline-block; padding:.32rem .65rem; border:1px solid #285644; background:#10261e; color:#87e0b9; border-radius:999px; font-size:.72rem; font-weight:700; }
    .subtle-card { background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:1rem 1.15rem; }
    .stButton>button, .stDownloadButton>button { border-radius:9px; }
    a { color:#9be7c6 !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


containers, _ = load_dataset("containers")
sensors, _ = load_dataset("sensors")
weather, _ = load_dataset("weather")
prices, _ = load_dataset("prices")
routes, _ = load_dataset("routes")
risk, _ = load_report("risk")

with st.sidebar:
    st.markdown('<div class="brand">atmo<span>sync</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Climate operations</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-label">Workspace</div>', unsafe_allow_html=True)
    st.selectbox("View as", ["Operations analyst", "Logistics manager", "Market analyst"], label_visibility="collapsed")
    st.markdown('<div class="section-label">Filter shipments</div>', unsafe_allow_html=True)

    commodities = sorted(containers["commodity"].dropna().astype(str).unique()) if "commodity" in containers else []
    commodity_options = ["All commodities"] + commodities
    selected_commodity = st.selectbox("Commodity", commodity_options)
    origins = sorted(containers["origin_city"].dropna().astype(str).unique()) if "origin_city" in containers else []
    origin_options = ["All origins"] + origins
    selected_origin = st.selectbox("Origin", origin_options)
    st.markdown("<div class='section-label'>Explore</div>", unsafe_allow_html=True)
    st.page_link("app.py", label="⌂  Dashboard", icon=None)
    st.page_link("pages/overview.py", label="◫  Environmental overview")
    st.page_link("pages/container_monitoring.py", label="◉  Container monitoring")
    st.page_link("pages/risk_analysis.py", label="△  Spoilage risk")
    st.page_link("pages/market_comparison.py", label="↗  Market comparison")
    st.page_link("pages/rerouting.py", label="⌁  Route analysis")
    st.markdown("<div style='height:1rem'></div><div class='subtle-card'><b style='color:#dce9e4'>Data status</b><br><span style='color:#8c9a9f;font-size:.8rem'>Project datasets loaded locally</span></div>", unsafe_allow_html=True)

filtered = containers.copy()
if selected_commodity != "All commodities" and "commodity" in filtered:
    filtered = filtered[filtered["commodity"].astype(str) == selected_commodity]
if selected_origin != "All origins" and "origin_city" in filtered:
    filtered = filtered[filtered["origin_city"].astype(str) == selected_origin]

filtered_ids = set(filtered["container_id"].astype(str)) if "container_id" in filtered else set()
sensor_view = sensors[sensors["container_id"].astype(str).isin(filtered_ids)].copy() if "container_id" in sensors else sensors.copy()
weather_view = weather.copy()
if selected_origin != "All origins" and "location_name" in weather_view:
    weather_view = weather_view[weather_view["location_name"].astype(str) == selected_origin]

top = st.columns([5, 1])
with top[0]:
    st.markdown("<span class='status-pill'>●  DATA CONNECTED</span>", unsafe_allow_html=True)
    st.title("Climate operations")
    st.caption("A live-style view of shipment conditions, environmental exposure, and route coverage.")
with top[1]:
    st.markdown("<div style='text-align:right;padding-top:1.1rem;color:#96a4a8;font-size:.8rem'>ATMSYNC  /  OVERVIEW</div>", unsafe_allow_html=True)

count_sensors = len(sensor_view)
temp = pd.to_numeric(sensor_view.get("temperature_c", pd.Series(dtype=float)), errors="coerce")
humidity = pd.to_numeric(sensor_view.get("humidity_pct", pd.Series(dtype=float)), errors="coerce")
weather_temp = pd.to_numeric(weather_view.get("temperature_2m_c", pd.Series(dtype=float)), errors="coerce")
active_count = int(sensor_view["sensor_status"].astype(str).str.lower().eq("active").sum()) if "sensor_status" in sensor_view else 0

m1, m2, m3, m4 = st.columns(4)
m1.metric("Monitored containers", f"{len(filtered):,}", f"of {len(containers):,} total")
m2.metric("Sensor observations", f"{count_sensors:,}", "selected shipment set")
m3.metric("Average cargo temperature", f"{temp.mean():.1f} °C" if temp.notna().any() else "—", "in-container readings")
m4.metric("Active sensor records", f"{active_count:,}", f"{humidity.mean():.0f}% avg humidity" if humidity.notna().any() else "sensor status")

st.markdown("<div class='section-label'>Shipment footprint</div>", unsafe_allow_html=True)
map_col, side_col = st.columns([1.9, 1])
with map_col:
    st.subheader("Container network")
    if not filtered.empty and {"origin_latitude", "origin_longitude"}.issubset(filtered.columns):
        points = filtered.copy()
        if not risk.empty and "container_id" in risk:
            points = points.merge(risk[[c for c in ["container_id", "risk_category"] if c in risk]], on="container_id", how="left")
        points["origin_latitude"] = pd.to_numeric(points["origin_latitude"], errors="coerce")
        points["origin_longitude"] = pd.to_numeric(points["origin_longitude"], errors="coerce")
        points = points.dropna(subset=["origin_latitude", "origin_longitude"])
        if not points.empty:
            fig = px.scatter_geo(
                points, lat="origin_latitude", lon="origin_longitude", color="risk_category" if "risk_category" in points else None,
                hover_name="container_id", hover_data={"commodity": True, "origin_city": True, "destination_market": True, "origin_latitude": False, "origin_longitude": False},
                color_discrete_map={"High Risk": "#fa857c", "Medium Risk": "#f2bd72", "Low Risk": "#73d4ae", "Low": "#73d4ae"},
            )
            fig.update_geos(
                scope="asia", center={"lat": 22, "lon": 80}, projection_type="mercator",
                showcountries=True, countrycolor="#38474d", showland=True, landcolor="#1c292e",
                showocean=True, oceancolor="#10171b", showlakes=True, lakecolor="#10171b",
                showcoastlines=True, coastlinecolor="#38474d", bgcolor="#12191e",
                lonaxis_range=[66, 99], lataxis_range=[5, 38],
            )
            fig.update_traces(marker={"size": 9, "opacity": .86, "line": {"width": 1, "color": "#dff7eb"}})
            fig.update_layout(height=430, margin={"l": 0, "r": 0, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8", legend_title_text="Risk")
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Location coordinates are not available for the selected shipments.")
    else:
        st.info("Container location fields are not available in the current dataset.")

with side_col:
    st.subheader("Environmental snapshot")
    weather_c = weather_temp.mean()
    humidity_mean = pd.to_numeric(weather_view.get("relative_humidity_2m_pct", pd.Series(dtype=float)), errors="coerce").mean()
    st.markdown(f"""<div class="subtle-card">
      <div style="color:#90a0a4;font-size:.78rem">OUTSIDE AIR · {selected_origin.upper() if selected_origin != 'All origins' else 'ALL STATIONS'}</div>
      <div style="font:700 2.2rem Manrope;color:#edf4f3;margin:.35rem 0">{f'{weather_c:.1f} °C' if pd.notna(weather_c) else '—'}</div>
      <div style="color:#a1afb2">{f'{humidity_mean:.0f}% relative humidity' if pd.notna(humidity_mean) else 'Weather humidity unavailable'}</div>
    </div>""", unsafe_allow_html=True)
    st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
    risk_view = risk[risk["container_id"].astype(str).isin(filtered_ids)] if not risk.empty and "container_id" in risk else risk
    if not risk_view.empty and "risk_category" in risk_view:
        counts = risk_view["risk_category"].astype(str).value_counts().rename_axis("Risk level").reset_index(name="Containers")
        risk_fig = px.bar(counts, x="Containers", y="Risk level", orientation="h", color="Risk level", color_discrete_map={"High Risk":"#fa857c", "Medium Risk":"#f2bd72", "Low Risk":"#73d4ae"})
        risk_fig.update_layout(height=230, margin={"l": 0, "r": 5, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8", showlegend=False, xaxis={"showgrid":False, "zeroline":False}, yaxis={"showgrid":False, "title":""})
        risk_fig.update_traces(marker_line_width=0)
        st.plotly_chart(risk_fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.caption("Run risk scoring to see the shipment risk distribution here.")

st.markdown("<div class='section-label'>Conditions and activity</div>", unsafe_allow_html=True)
chart_col, activity_col = st.columns([1.55, 1])
with chart_col:
    st.subheader("Cargo temperature trend")
    if not sensor_view.empty and "event_timestamp_utc" in sensor_view and "temperature_c" in sensor_view:
        trend = sensor_view[["event_timestamp_utc", "temperature_c"]].copy()
        trend["event_timestamp_utc"] = pd.to_datetime(trend["event_timestamp_utc"], errors="coerce", utc=True)
        trend["temperature_c"] = pd.to_numeric(trend["temperature_c"], errors="coerce")
        trend = trend.dropna().set_index("event_timestamp_utc").sort_index()
        if len(trend) > 6000:
            trend = trend.resample("3h").mean().dropna()
        fig = px.line(trend.reset_index(), x="event_timestamp_utc", y="temperature_c", labels={"event_timestamp_utc":"Time (UTC)", "temperature_c":"Temperature (°C)"})
        fig.update_traces(line_color="#72d6b1", line_width=2, fill="tozeroy", fillcolor="rgba(114,214,177,.08)")
        fig.update_layout(height=300, margin={"l": 8, "r": 8, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#9eabad", xaxis={"showgrid":False, "title":""}, yaxis={"gridcolor":"#27343a", "title":"°C"})
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Temperature observations are not available for the current filter.")

with activity_col:
    st.subheader("Shipment register")
    display_cols = [c for c in ["container_id", "commodity", "origin_city", "destination_market", "capacity_kg"] if c in filtered.columns]
    if display_cols:
        view = filtered[display_cols].head(8).copy()
        if "capacity_kg" in view:
            view["capacity_kg"] = pd.to_numeric(view["capacity_kg"], errors="coerce").map(lambda x: f"{x:,.0f} kg" if pd.notna(x) else "—")
        st.dataframe(view, hide_index=True, use_container_width=True, height=300)
    else:
        st.info("Shipment details are not available.")

st.caption("Data is loaded from the project datasets. Some bundled records are marked synthetic or illustrative in their source notes.")
