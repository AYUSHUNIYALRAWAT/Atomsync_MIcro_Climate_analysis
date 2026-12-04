import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.data_loader import find_column, load_report


st.title("Spoilage risk analysis")
st.caption("Review container risk scores and spoilage screening results.")

risk_data, risk_source = load_report("risk")
prediction_data, prediction_source = load_report("spoilage")

if risk_data.empty and prediction_data.empty:
    st.warning("No risk or spoilage model output is available yet. Generate risk scores or predictions to populate this page.")
    st.stop()

if not risk_data.empty:
    risk_data = risk_data.copy()
    category_col = find_column(risk_data, ["risk_category", "risk_level"])
    score_col = find_column(risk_data, ["risk_score", "score"])
    container_col = find_column(risk_data, ["container_id", "container", "shipment_id"])
    action_col = find_column(risk_data, ["recommended_action", "action"])
    avg_temp_col = find_column(risk_data, ["avg_temperature", "average_temperature", "temperature_mean_c"])
    avg_humidity_col = find_column(risk_data, ["avg_humidity", "average_humidity", "humidity_mean_pct"])

    if score_col:
        risk_data[score_col] = pd.to_numeric(risk_data[score_col], errors="coerce")
    for col in [avg_temp_col, avg_humidity_col]:
        if col:
            risk_data[col] = pd.to_numeric(risk_data[col], errors="coerce")

    filters = st.columns([1.4, 1, 1])
    if category_col:
        categories = sorted(risk_data[category_col].dropna().astype(str).unique())
        selected_categories = filters[0].multiselect("Risk category", categories, default=categories, key="risk_categories")
        view = risk_data[risk_data[category_col].astype(str).isin(selected_categories)].copy()
    else:
        view = risk_data.copy()
        filters[0].caption("Risk category unavailable")

    if score_col and risk_data[score_col].notna().any():
        maximum_score = float(risk_data[score_col].max())
        minimum_score = float(risk_data[score_col].min())
        score_range = filters[1].slider(
            "Score range", min_value=minimum_score, max_value=maximum_score,
            value=(minimum_score, maximum_score), key="risk_score_range",
        )
        view = view[view[score_col].between(score_range[0], score_range[1])]
    else:
        filters[1].caption("Risk score unavailable")

    search = filters[2].text_input("Find container", placeholder="e.g. CONT-0001", key="risk_search")
    if search and container_col:
        view = view[view[container_col].astype(str).str.contains(search, case=False, na=False)]

    st.caption(f"Source: {risk_source.name} · {len(view):,} of {len(risk_data):,} containers shown")

    view_categories = view[category_col].astype(str).str.lower() if category_col and not view.empty else pd.Series(dtype=str)
    high_count = int(view_categories.str.contains("high", na=False).sum())
    medium_count = int(view_categories.str.contains("medium", na=False).sum())
    low_count = int(view_categories.str.contains("low", na=False).sum())
    average_score = view[score_col].mean() if score_col and not view.empty else None
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("High risk", f"{high_count:,}")
    m2.metric("Medium risk", f"{medium_count:,}")
    m3.metric("Low risk", f"{low_count:,}")
    m4.metric("Average score", f"{average_score:.1f}/100" if pd.notna(average_score) else "—")

    if view.empty:
        st.info("No containers match the selected filters.")
    else:
        left, right = st.columns([1, 1.15])
        with left:
            st.subheader("Risk distribution")
            if category_col:
                distribution = view[category_col].fillna("Unclassified").astype(str).value_counts().rename_axis("Risk category").reset_index(name="Containers")
                fig = px.bar(
                    distribution, x="Containers", y="Risk category", orientation="h", color="Risk category",
                    color_discrete_map={"High Risk": "#fa857c", "Medium Risk": "#f2bd72", "Low Risk": "#73d4ae", "Unclassified": "#718993"},
                )
                fig.update_layout(height=300, margin={"l": 8, "r": 8, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8", showlegend=False, xaxis={"showgrid": False, "title": "Containers"}, yaxis={"title": ""})
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.info("Risk category field is unavailable.")

        with right:
            st.subheader("Highest scored containers")
            if score_col:
                top = view.sort_values(score_col, ascending=False).head(12).copy()
                name_col = container_col if container_col else score_col
                fig = px.bar(
                    top.sort_values(score_col), x=score_col, y=name_col, orientation="h",
                    color=category_col if category_col else None,
                    color_discrete_map={"High Risk": "#fa857c", "Medium Risk": "#f2bd72", "Low Risk": "#73d4ae"},
                    labels={score_col: "Risk score", name_col: "Container"},
                )
                fig.update_layout(height=300, margin={"l": 8, "r": 8, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8", xaxis={"range": [0, max(100, float(top[score_col].max()))], "gridcolor": "#27343a", "title": "Score"}, yaxis={"title": ""}, legend_title_text="")
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.info("Risk scores are unavailable.")

        if score_col and avg_temp_col and avg_humidity_col:
            st.subheader("Temperature and humidity profile")
            scatter = view.dropna(subset=[avg_temp_col, avg_humidity_col]).copy()
            if not scatter.empty:
                fig = px.scatter(
                    scatter, x=avg_temp_col, y=avg_humidity_col,
                    color=category_col if category_col else score_col,
                    size=score_col, hover_name=container_col if container_col else None,
                    hover_data={c: True for c in [score_col, action_col] if c and c in scatter.columns},
                    color_discrete_map={"High Risk": "#fa857c", "Medium Risk": "#f2bd72", "Low Risk": "#73d4ae"},
                    labels={avg_temp_col: "Average temperature (°C)", avg_humidity_col: "Average humidity (%)", score_col: "Risk score"},
                )
                fig.update_layout(height=340, margin={"l": 8, "r": 8, "t": 8, "b": 0}, paper_bgcolor="#12191e", plot_bgcolor="#12191e", font_color="#a8b5b8", xaxis={"gridcolor": "#27343a"}, yaxis={"gridcolor": "#27343a"}, legend_title_text="Risk category")
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        st.subheader("Container assessments")
        preferred_cols = [c for c in [container_col, category_col, score_col, avg_temp_col, avg_humidity_col, action_col] if c and c in view.columns]
        st.dataframe(view[preferred_cols] if preferred_cols else view, use_container_width=True, hide_index=True)
        st.download_button("Download filtered risk scores", view.to_csv(index=False).encode("utf-8"), "atmosync_risk_scores.csv", "text/csv")

st.divider()
st.subheader("Spoilage screening results")
if not prediction_data.empty:
    st.caption(f"Trained model output · Source: {prediction_source.name} · {len(prediction_data):,} records")
    st.dataframe(prediction_data, use_container_width=True, hide_index=True)
    st.download_button("Download prediction records", prediction_data.to_csv(index=False).encode("utf-8"), "atmosync_spoilage_predictions.csv", "text/csv")
elif not risk_data.empty and category_col:
    st.success("Demo estimates are shown using the existing rule-based risk scores.")
    st.caption("These are screening tiers, not trained machine-learning predictions. No probability is inferred.")
    demo = view.copy()
    demo["Screening estimate"] = demo[category_col].astype(str).map({
        "High Risk": "Elevated screening risk",
        "Medium Risk": "Monitor conditions",
        "Low Risk": "Lower screening risk",
    }).fillna("Review conditions")
    demo_cols = [
        c for c in [container_col, "Screening estimate", category_col, score_col,
                    avg_temp_col, avg_humidity_col, action_col]
        if c and c in demo.columns
    ]
    demo_high = int(demo[category_col].astype(str).str.contains("high", case=False, na=False).sum())
    demo_medium = int(demo[category_col].astype(str).str.contains("medium", case=False, na=False).sum())
    demo_low = int(demo[category_col].astype(str).str.contains("low", case=False, na=False).sum())
    d1, d2, d3 = st.columns(3)
    d1.metric("Elevated screening risk", f"{demo_high:,}")
    d2.metric("Monitor conditions", f"{demo_medium:,}")
    d3.metric("Lower screening risk", f"{demo_low:,}")
    st.dataframe(demo[demo_cols] if demo_cols else demo, use_container_width=True, hide_index=True)
    st.download_button("Download demo estimates", demo.to_csv(index=False).encode("utf-8"), "atmosync_demo_screening_estimates.csv", "text/csv")
else:
    st.info("No risk scores are available to display. Add historical spoilage labels to train the machine-learning model, or generate rule-based risk scores for a demo.")

st.caption("Risk scores are rule-based screening indicators. They are not certified food-safety decisions; verify handling limits and inspect source notes before acting.")
