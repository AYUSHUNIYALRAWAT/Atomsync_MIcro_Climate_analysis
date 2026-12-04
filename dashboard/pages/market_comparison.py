import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.data_loader import find_column, load_dataset


st.title("Market price comparison")
st.caption("Compare commodity prices across markets and track how prices change over time.")

data, source = load_dataset("prices")
if data.empty:
    st.error("Market price dataset is not available.")
    st.stop()

market_col = find_column(data, ["market_name", "market", "destination", "city"])
commodity_col = find_column(data, ["commodity", "commodity_name", "product", "crop"])
date_col = find_column(data, ["price_date", "date", "timestamp"])
price_col = find_column(
    data,
    ["modal_price_inr_per_kg", "modal_price_inr_per_quintal", "price_per_kg", "price", "market_price", "unit_price"],
)
arrival_col = find_column(data, ["arrival_quantity_quintal", "arrival_quantity", "quantity"])

st.caption(f"Source: {source.name} · {len(data):,} records")

if not market_col or not commodity_col or not price_col:
    st.warning("This dataset needs recognizable commodity, market, and modal price columns to build the comparison.")
    st.dataframe(data.head(100), use_container_width=True, hide_index=True)
    st.stop()

data = data.copy()
data[commodity_col] = data[commodity_col].astype(str)
data[market_col] = data[market_col].astype(str)
data[price_col] = pd.to_numeric(data[price_col], errors="coerce")
if date_col:
    data[date_col] = pd.to_datetime(data[date_col], errors="coerce")
data = data.dropna(subset=[price_col])

if "per_quintal" in price_col:
    data[price_col] = data[price_col] / 100
    unit = "₹/kg"
elif "per_kg" in price_col:
    unit = "₹/kg"
else:
    unit = "₹ (source unit)"

filters = st.columns([1, 1.5, 1.4])
commodities = sorted(data[commodity_col].dropna().unique())
selected_commodity = filters[0].selectbox("Commodity", commodities, key="market_page_commodity")
view = data[data[commodity_col] == selected_commodity].copy()

if date_col and view[date_col].notna().any():
    valid_dates = view[date_col].dropna()
    date_range = filters[1].date_input(
        "Date range",
        value=(valid_dates.min().date(), valid_dates.max().date()),
        min_value=valid_dates.min().date(),
        max_value=valid_dates.max().date(),
        key="market_page_dates",
    )
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
        view = view[view[date_col].dt.date.between(start_date, end_date)]
else:
    filters[1].caption("Date range unavailable")

market_averages = view.groupby(market_col)[price_col].mean().sort_values(ascending=False)
default_markets = market_averages.head(6).index.tolist()
markets = sorted(view[market_col].dropna().unique())
selected_markets = filters[2].multiselect(
    "Markets", markets, default=default_markets, key="market_page_markets"
)
comparison_data = view[view[market_col].isin(selected_markets)].copy()

if comparison_data.empty:
    st.info("Choose one or more markets in the filter to see a comparison.")
    st.stop()

comparison = comparison_data.groupby(market_col)[price_col].mean().sort_values(ascending=False)
avg_price = comparison_data[price_col].mean()
highest_market = comparison.index[0]
lowest_market = comparison.index[-1]
highest_price = comparison.iloc[0]
lowest_price = comparison.iloc[-1]

st.subheader(f"{selected_commodity} · market snapshot")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Average modal price", f"₹{avg_price:,.2f}" if unit.startswith("₹/") else f"{avg_price:,.2f}", unit)
k2.metric("Highest market average", f"₹{highest_price:,.2f}" if unit.startswith("₹/") else f"{highest_price:,.2f}", highest_market)
k3.metric("Lowest market average", f"₹{lowest_price:,.2f}" if unit.startswith("₹/") else f"{lowest_price:,.2f}", lowest_market)
k4.metric("Market price spread", f"₹{highest_price-lowest_price:,.2f}" if unit.startswith("₹/") else f"{highest_price-lowest_price:,.2f}", unit)

left, right = st.columns([1.05, 1])
with left:
    st.markdown("**Average price by market**")
    bars = comparison.rename("Average price").rename_axis("Market").reset_index().sort_values("Average price")
    fig = px.bar(
        bars, x="Average price", y="Market", orientation="h",
        labels={"Average price": f"Average price ({unit})"},
        color="Average price", color_continuous_scale=[[0, "#356e61"], [1, "#72d6b1"]],
    )
    fig.update_layout(
        height=max(320, 38 * len(bars) + 80), margin={"l": 8, "r": 8, "t": 10, "b": 8},
        paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8",
        coloraxis_showscale=False, xaxis={"gridcolor": "#27343a", "title": f"Average price ({unit})"}, yaxis={"title": ""},
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with right:
    st.markdown("**Price movement over time**")
    if date_col and comparison_data[date_col].nunique() > 1:
        trend = comparison_data.dropna(subset=[date_col]).groupby([date_col, market_col], as_index=False)[price_col].mean()
        fig = px.line(
            trend, x=date_col, y=price_col, color=market_col,
            labels={date_col: "Date", price_col: f"Price ({unit})", market_col: "Market"},
        )
        fig.update_layout(
            height=360, margin={"l": 8, "r": 8, "t": 10, "b": 8},
            paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8",
            hovermode="x unified", xaxis={"showgrid": False, "title": ""},
            yaxis={"gridcolor": "#27343a", "title": f"Price ({unit})"},
            legend={"orientation": "h", "y": -0.25, "x": 0},
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("The selected date range has only one date, so a time trend is not available.")

st.subheader("Market ranking")
ranking = comparison.rename(f"Average modal price ({unit})").rename_axis("Market").reset_index()
if arrival_col:
    arrivals = comparison_data.groupby(market_col)[arrival_col].sum(min_count=1).rename("Total arrivals (quintal)")
    ranking = ranking.merge(arrivals, left_on="Market", right_index=True, how="left")
st.dataframe(ranking, use_container_width=True, hide_index=True)

with st.expander("View filtered source records"):
    st.dataframe(comparison_data, use_container_width=True, hide_index=True)

source_type_col = find_column(data, ["source_type"])
if source_type_col and data[source_type_col].astype(str).str.contains("synthetic|placeholder|estimate", case=False, na=False).any():
    st.caption("Some project market records are synthetic or placeholders. Check the source notes before treating values as live quotes.")
