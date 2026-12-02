import streamlit as st
import pandas as pd

from dashboard.components.data_loader import (
    load_dataset,
    load_report,
    find_column
)


st.title("🚚 Shipment Rerouting Analysis")


st.markdown("""
Evaluate alternative markets and transportation routes
using AtmoSync market and route information.
""")


# Load route dataset
routes, route_source = load_dataset("routes")

# Load market data
prices, price_source = load_dataset("prices")

# Load existing analytics output
recommendations, recommendation_source = load_report(
    "rerouting"
)


st.header("Transportation Route Analysis")


if not routes.empty:

    st.caption(f"Route dataset: {route_source.name}")

    origin_col = find_column(
        routes,
        ["origin", "source_market", "from_market", "origin_market"]
    )

    destination_col = find_column(
        routes,
        ["destination", "destination_market", "to_market", "market"]
    )

    cost_col = find_column(
        routes,
        ["cost", "transport_cost", "shipping_cost", "route_cost"]
    )

    distance_col = find_column(
        routes,
        ["distance", "distance_km", "km"]
    )

    time_col = find_column(
        routes,
        ["time", "transit_time", "duration", "transit_days"]
    )

    if origin_col and destination_col:

        origins = sorted(
            routes[origin_col].dropna().astype(str).unique()
        )

        if origins:

            selected_origin = st.selectbox(
                "Select Origin Market",
                origins
            )

            filtered = routes[
                routes[origin_col].astype(str)
                == selected_origin
            ].copy()

            st.subheader("Available Alternative Routes")

            st.dataframe(
                filtered,
                use_container_width=True,
                hide_index=True
            )

            if cost_col:

                filtered[cost_col] = pd.to_numeric(
                    filtered[cost_col],
                    errors="coerce"
                )

                st.subheader("Transportation Cost")

                st.bar_chart(
                    filtered.set_index(destination_col)[cost_col]
                )

            if distance_col:

                filtered[distance_col] = pd.to_numeric(
                    filtered[distance_col],
                    errors="coerce"
                )

                st.subheader("Route Distance")

                st.bar_chart(
                    filtered.set_index(destination_col)[distance_col]
                )

            if time_col:

                filtered[time_col] = pd.to_numeric(
                    filtered[time_col],
                    errors="coerce"
                )

                st.subheader("Transit Time")

                st.bar_chart(
                    filtered.set_index(destination_col)[time_col]
                )

    else:

        st.warning(
            "Origin and destination columns were not identified."
        )

else:

    st.warning("Route dataset not available.")


st.divider()


st.header("Alternative Market Prices")


if not prices.empty:

    st.dataframe(
        prices,
        use_container_width=True,
        hide_index=True
    )

else:

    st.warning("Market price data not available.")


st.divider()


st.header("Rerouting Recommendations")


if not recommendations.empty:

    st.success(
        "Existing rerouting analysis results loaded."
    )

    st.dataframe(
        recommendations,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No rerouting recommendation report found. "
        "Run analytics/rerouting_analysis.py first."
    )


st.caption(
    "Rerouting decisions should account for transportation "
    "cost, transit time, expected product condition, "
    "market price and remaining shelf life."
)