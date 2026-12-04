import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.data_loader import find_column, load_dataset, load_report


st.title("Shipment rerouting")
st.caption("Compare route time, distance, estimated cost, and destination market prices before reviewing alternatives.")

routes, route_source = load_dataset("routes")
prices, price_source = load_dataset("prices")
recommendations, recommendation_source = load_report("rerouting")

if routes.empty:
    st.warning("Route data is not available.")
    if not recommendations.empty:
        st.subheader("Existing recommendations")
        st.caption(f"Source: {recommendation_source.name}")
        st.dataframe(recommendations, use_container_width=True, hide_index=True)
    st.stop()

origin_col = find_column(routes, ["origin_city", "origin", "source_market", "from_market", "origin_market"])
destination_col = find_column(routes, ["destination_city", "destination", "destination_market", "to_market", "market"])
cost_col = find_column(routes, ["estimated_extra_cost_inr", "cost", "transport_cost", "shipping_cost", "route_cost"])
distance_col = find_column(routes, ["distance_km_est", "distance", "distance_km", "km"])
time_col = find_column(routes, ["estimated_travel_hours", "time", "transit_time", "duration", "transit_days"])

if not origin_col or not destination_col:
    st.warning("The route dataset needs identifiable origin and destination fields.")
    st.dataframe(routes, use_container_width=True, hide_index=True)
    st.stop()

route_data = routes.copy()
for column in [cost_col, distance_col, time_col]:
    if column:
        route_data[column] = pd.to_numeric(route_data[column], errors="coerce")

filters = st.columns([1, 1, 1])
origins = sorted(route_data[origin_col].dropna().astype(str).unique())
selected_origin = filters[0].selectbox("Shipment origin", origins, key="reroute_origin")
view = route_data[route_data[origin_col].astype(str) == selected_origin].copy()

commodity_col = find_column(prices, ["commodity", "commodity_name", "product", "crop"])
market_col = find_column(prices, ["market_name", "market", "destination_market"])
city_col = find_column(prices, ["city", "destination_city", "location_name"])
price_col = find_column(prices, ["modal_price_inr_per_kg", "modal_price_inr_per_quintal", "price_per_kg", "price", "market_price"])
date_col = find_column(prices, ["price_date", "date", "timestamp"])

commodity = None
price_by_destination = pd.DataFrame()
origin_price = None
price_unit = "₹ (source unit)"

if not prices.empty and commodity_col and price_col:
    price_data = prices.copy()
    price_data[commodity_col] = price_data[commodity_col].astype(str)
    price_data[price_col] = pd.to_numeric(price_data[price_col], errors="coerce")
    if date_col:
        price_data[date_col] = pd.to_datetime(price_data[date_col], errors="coerce")
        price_data = price_data.dropna(subset=[date_col])
    price_data = price_data.dropna(subset=[price_col])
    if "per_quintal" in price_col:
        price_data[price_col] = price_data[price_col] / 100
        price_unit = "₹/kg"
    elif "per_kg" in price_col:
        price_unit = "₹/kg"

    commodity_options = sorted(price_data[commodity_col].dropna().unique())
    if commodity_options:
        commodity = filters[1].selectbox("Commodity", commodity_options, key="reroute_commodity")
        price_data = price_data[price_data[commodity_col] == commodity]
        if date_col and not price_data.empty:
            latest_date = price_data[date_col].max()
            price_data = price_data[price_data[date_col] == latest_date]
            filters[1].caption(f"Market prices for {latest_date:%d %b %Y}")
        if city_col:
            price_by_destination = price_data.groupby(city_col)[price_col].mean().rename("Destination modal price").reset_index()
            price_by_destination[city_col] = price_by_destination[city_col].astype(str).str.casefold()
            origin_match = price_by_destination[price_by_destination[city_col] == selected_origin.casefold()]
            if not origin_match.empty:
                origin_price = float(origin_match["Destination modal price"].iloc[0])
        elif market_col:
            price_by_destination = price_data.groupby(market_col)[price_col].mean().rename("Destination modal price").reset_index()
            price_by_destination[market_col] = price_by_destination[market_col].astype(str).str.casefold()
    else:
        filters[1].caption("Commodity price data unavailable")
else:
    filters[1].caption("Market price fields unavailable")

sort_options = {"Lowest estimated cost": cost_col, "Shortest distance": distance_col, "Fastest route": time_col}
available_sorts = [label for label, column in sort_options.items() if column]
sort_choice = filters[2].selectbox("Rank routes by", available_sorts or ["Destination"], key="reroute_sort")

if not price_by_destination.empty:
    dest_key = city_col if city_col else market_col
    view["_destination_key"] = view[destination_col].astype(str).str.casefold()
    price_by_destination = price_by_destination.rename(columns={dest_key: "_destination_key"})
    view = view.merge(price_by_destination, on="_destination_key", how="left")
    view = view.drop(columns=["_destination_key"])
    if origin_price is not None:
        view["Price difference vs origin"] = view["Destination modal price"] - origin_price

sort_col = sort_options.get(sort_choice)
if sort_col:
    view = view.sort_values(sort_col, ascending=True, na_position="last")
else:
    view = view.sort_values(destination_col)

st.caption(f"Route source: {route_source.name} · {len(view)} alternatives from {selected_origin}")
if not price_by_destination.empty and date_col:
    st.caption("Displayed prices use the latest date available for the selected commodity. Price differences describe the market quote only and do not account for shipping cost or shipment volume.")

if view.empty:
    st.info("No alternatives are available from this origin.")
else:
    fastest = view.loc[view[time_col].idxmin()] if time_col and view[time_col].notna().any() else None
    cheapest = view.loc[view[cost_col].idxmin()] if cost_col and view[cost_col].notna().any() else None
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Alternative routes", f"{len(view):,}")
    k2.metric("Fastest estimate", f"{fastest[time_col]:.1f} hrs" if fastest is not None else "—", str(fastest[destination_col]) if fastest is not None else None)
    k3.metric("Lowest extra cost", f"₹{cheapest[cost_col]:,.0f}" if cheapest is not None else "—", str(cheapest[destination_col]) if cheapest is not None else None)
    if "Destination modal price" in view and view["Destination modal price"].notna().any():
        best_price_row = view.loc[view["Destination modal price"].idxmax()]
        k4.metric("Highest destination quote", f"₹{best_price_row['Destination modal price']:,.2f}", str(best_price_row[destination_col]))
    else:
        k4.metric("Market price coverage", "Unavailable")

    st.subheader("Compare alternatives")
    chart_left, chart_right = st.columns([1.1, 1])
    with chart_left:
        if distance_col and time_col:
            plot = view.copy()
            fig = px.scatter(
                plot, x=distance_col, y=time_col, color=destination_col,
                size=cost_col if cost_col else None, hover_name=destination_col,
                hover_data={c: True for c in [distance_col, time_col, cost_col, "Destination modal price", "Price difference vs origin"] if c and c in plot.columns},
                labels={distance_col: "Estimated distance (km)", time_col: "Estimated travel time (hours)", destination_col: "Destination", cost_col: "Estimated extra cost (₹)" if cost_col else ""},
            )
            fig.update_layout(height=340, margin={"l": 8, "r": 8, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8", xaxis={"gridcolor": "#27343a"}, yaxis={"gridcolor": "#27343a"}, legend_title_text="Destination")
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Route distance and travel-time fields are needed for the route profile chart.")

    with chart_right:
        st.markdown("**Route ranking**")
        display_cols = [c for c in [destination_col, distance_col, time_col, cost_col, "Destination modal price", "Price difference vs origin"] if c and c in view.columns]
        ranking = view[display_cols].copy()
        rename = {destination_col: "Destination"}
        if distance_col: rename[distance_col] = "Distance (km)"
        if time_col: rename[time_col] = "Travel time (hours)"
        if cost_col: rename[cost_col] = "Estimated extra cost (₹)"
        ranking = ranking.rename(columns=rename)
        if "Destination modal price" in ranking:
            ranking = ranking.rename(columns={"Destination modal price": f"Market quote ({price_unit})"})
        st.dataframe(ranking, use_container_width=True, hide_index=True, height=340)
        st.download_button("Download route comparison", ranking.to_csv(index=False).encode("utf-8"), "atmosync_route_comparison.csv", "text/csv")

st.divider()
st.subheader("Recommended routes")
if recommendations.empty:
    st.info("No route ranking report is available. Run analytics/rerouting_analysis.py to generate it.")
else:
    recommendation_view = recommendations.copy()
    recommendation_origin_col = find_column(recommendation_view, ["origin_city", "origin"])
    recommendation_destination_col = find_column(recommendation_view, ["destination_city", "destination"])
    rank_col = find_column(recommendation_view, ["route_rank", "rank"])
    score_col = find_column(recommendation_view, ["route_score", "score"])
    if recommendation_origin_col:
        recommendation_view = recommendation_view[
            recommendation_view[recommendation_origin_col].astype(str).str.casefold()
            == selected_origin.casefold()
        ]
    if rank_col:
        recommendation_view[rank_col] = pd.to_numeric(recommendation_view[rank_col], errors="coerce")
        recommendation_view = recommendation_view.sort_values(rank_col).head(5)

    st.caption(f"Source: {recommendation_source.name} · {len(recommendation_view):,} recommendations for {selected_origin}")
    st.caption("Ranking weights: estimated distance 30%, travel time 30%, and extra cost 40%. Lower route score ranks higher.")
    if recommendation_view.empty:
        st.info("The report has no recommendations for this origin. Re-run analytics/rerouting_analysis.py after updating the route data.")
    else:
        if recommendation_destination_col:
            best = recommendation_view.iloc[0]
            best_score = pd.to_numeric(pd.Series([best[score_col]]), errors="coerce").iloc[0] if score_col else None
            st.success(
                f"Top ranked from {selected_origin}: {best[recommendation_destination_col]}"
                + (f" · route score {best_score:.3f}" if pd.notna(best_score) else "")
            )
        st.dataframe(recommendation_view, use_container_width=True, hide_index=True)

source_type_col = find_column(routes, ["route_source_type", "source_type"])
if source_type_col and routes[source_type_col].astype(str).str.contains("synthetic|estimate|illustrative", case=False, na=False).any():
    st.caption("Recommendations rank the route estimates only; they do not optimize for shelf life or shipment-specific economics. Route distances, travel times, and costs are illustrative. Confirm with a live routing provider before operational use.")
price_source_type = find_column(prices, ["source_type"])
if price_source_type and prices[price_source_type].astype(str).str.contains("synthetic|placeholder", case=False, na=False).any():
    st.caption("Some market prices are synthetic placeholders. Check source notes before treating quotes as current market data.")
