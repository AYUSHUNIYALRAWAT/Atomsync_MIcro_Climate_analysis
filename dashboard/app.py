import streamlit as st

from dashboard.components.data_loader import load_dataset


st.set_page_config(
    page_title="AtmoSync Analytics",
    page_icon="🌿",
    layout="wide"
)


st.title("🌿 AtmoSync")
st.subheader("Micro-Climate Arbitrage Analytics")

st.markdown("""
Welcome to the AtmoSync Analytics Platform.

This platform monitors agricultural shipments using
environmental sensor data, machine learning and market analytics.

### Main capabilities

- Real-time-ready container monitoring using available sensor records
- Environmental condition analysis
- Spoilage risk assessment
- Commodity market comparison
- Alternative route analysis
""")


# Load project datasets
containers, _ = load_dataset("containers")
sensors, _ = load_dataset("sensors")
weather, _ = load_dataset("weather")
prices, _ = load_dataset("prices")
routes, _ = load_dataset("routes")


st.divider()

st.header("Project Overview")


col1, col2, col3, col4, col5 = st.columns(5)


col1.metric(
    "Containers",
    len(containers)
)

col2.metric(
    "Sensor Records",
    len(sensors)
)

col3.metric(
    "Weather Records",
    len(weather)
)

col4.metric(
    "Market Records",
    len(prices)
)

col5.metric(
    "Available Routes",
    len(routes)
)


st.divider()

st.header("AtmoSync Modules")


col1, col2 = st.columns(2)


with col1:

    st.info("""
    **1. Data Engineering**

    Data ingestion, cleaning, validation and transformation.
    """)

    st.info("""
    **2. Environmental Monitoring**

    Temperature, humidity and vibration analysis.
    """)

    st.info("""
    **3. Spoilage Risk Analysis**

    Identifying shipments that require attention.
    """)


with col2:

    st.success("""
    **4. Machine Learning**

    Spoilage prediction using historical labelled data.
    """)

    st.success("""
    **5. Market Analysis**

    Comparing commodity prices across markets.
    """)

    st.success("""
    **6. Rerouting Analysis**

    Evaluating alternative markets and transportation routes.
    """)


st.divider()

st.subheader("Dataset Availability")


for name, data in [
    ("Containers", containers),
    ("Sensors", sensors),
    ("Weather", weather),
    ("Market Prices", prices),
    ("Routes", routes)
]:

    if data.empty:
        st.warning(f"{name}: Dataset not found.")

    else:
        st.success(f"{name}: {len(data)} records loaded.")


st.caption("AtmoSync | Data Engineering | Data Analytics | Machine Learning")