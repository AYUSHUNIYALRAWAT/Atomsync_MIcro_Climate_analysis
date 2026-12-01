import streamlit as st
import pandas as pd

from dashboard.components.data_loader import (
    load_dataset,
    find_column
)


st.title("💰 Market Price Comparison")


data, source = load_dataset("prices")


if data.empty:

    st.error("Market price dataset not available.")

    st.stop()


st.caption(f"Data source: {source.name}")


# Identify columns
market_col = find_column(
    data,
    ["market", "market_name", "destination", "city"]
)

commodity_col = find_column(
    data,
    ["commodity", "product", "crop", "commodity_name"]
)

price_col = find_column(
    data,
    ["price", "market_price", "price_per_kg", "unit_price"]
)


st.header("Commodity Selection")


if commodity_col:

    commodities = sorted(
        data[commodity_col].dropna().astype(str).unique()
    )

    selected = st.selectbox(
        "Select Commodity",
        ["All Commodities"] + commodities
    )

    if selected != "All Commodities":

        data = data[
            data[commodity_col].astype(str) == selected
        ]


if price_col:

    data[price_col] = pd.to_numeric(
        data[price_col],
        errors="coerce"
    )

    valid_prices = data[price_col].dropna()

    col1, col2 = st.columns(2)

    col1.metric(
        "Average Price",
        f"{valid_prices.mean():.2f}"
        if not valid_prices.empty else "N/A"
    )

    col2.metric(
        "Maximum Price",
        f"{valid_prices.max():.2f}"
        if not valid_prices.empty else "N/A"
    )


    if market_col:

        st.divider()

        st.subheader("Market-wise Price Comparison")

        comparison = data.groupby(
            market_col
        )[price_col].mean().sort_values(
            ascending=False
        )

        st.bar_chart(comparison)

        st.subheader("Market Ranking")

        st.dataframe(
            comparison.reset_index(),
            use_container_width=True,
            hide_index=True
        )

else:

    st.warning(
        "Price column not identified. "
        "Check the columns in your market CSV."
    )


st.divider()

st.subheader("Market Dataset")

st.dataframe(
    data,
    use_container_width=True,
    hide_index=True
)