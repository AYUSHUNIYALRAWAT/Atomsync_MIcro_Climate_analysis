
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "AtmoSync_Raw_Dataset"
OUTPUT_DIR = BASE_DIR / "reports" / "project_reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = DATA_DIR / "market_routes_raw.csv"


def rerouting_analysis():

    print("\nLoading shipment route data...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {INPUT_FILE}")

    routes = pd.read_csv(INPUT_FILE)

    required_columns = [
        "route_id",
        "origin_city",
        "destination_city",
        "distance_km_est",
        "estimated_travel_hours",
        "estimated_extra_cost_inr"
    ]

    missing = [
        col for col in required_columns
        if col not in routes.columns
    ]

    if missing:
        raise ValueError(f"Missing route columns: {missing}")

    # Convert route metrics to numeric values
    numeric_columns = [
        "distance_km_est",
        "estimated_travel_hours",
        "estimated_extra_cost_inr"
    ]

    for column in numeric_columns:
        routes[column] = pd.to_numeric(
            routes[column], errors="coerce"
        )

    # Remove invalid records
    routes = routes.dropna(
        subset=[
            "origin_city",
            "destination_city",
            "distance_km_est",
            "estimated_travel_hours",
            "estimated_extra_cost_inr"
        ]
    ).copy()

    # Remove negative route measurements
    for column in numeric_columns:
        routes = routes[routes[column] >= 0]

    if routes.empty:
        raise ValueError("No valid shipment routes available.")

    # Group routes by origin and destination
    route_summary = routes.groupby(
        ["origin_city", "destination_city"],
        as_index=False
    ).agg(
        distance_km=("distance_km_est", "min"),
        estimated_travel_hours=("estimated_travel_hours", "min"),
        transportation_cost_inr=("estimated_extra_cost_inr", "min"),
        route_count=("route_id", "count")
    )

    # Normalize route metrics
    for column in [
        "distance_km",
        "estimated_travel_hours",
        "transportation_cost_inr"
    ]:

        minimum = route_summary[column].min()
        maximum = route_summary[column].max()

        if maximum == minimum:
            route_summary[column + "_normalized"] = 0.0

        else:
            route_summary[column + "_normalized"] = (
                (route_summary[column] - minimum)
                / (maximum - minimum)
            )

    # Combined route score
    # Lower score means a better route under these weights.
    route_summary["route_score"] = (
        route_summary["distance_km_normalized"] * 0.30
        + route_summary["estimated_travel_hours_normalized"] * 0.30
        + route_summary["transportation_cost_inr_normalized"] * 0.40
    )

    # Rank routes
    route_summary = route_summary.sort_values(
        by="route_score",
        ascending=True
    ).reset_index(drop=True)

    route_summary["route_rank"] = (
        route_summary.index + 1
    )

    # Save report
    report_path = OUTPUT_DIR / "rerouting_recommendations.csv"

    route_summary.to_csv(
        report_path,
        index=False
    )

    print("\n" + "=" * 55)
    print("ATMOSYNC REROUTING ANALYSIS")
    print("=" * 55)

    print("\nRecommended Routes:")

    print(
        route_summary[
            [
                "origin_city",
                "destination_city",
                "distance_km",
                "estimated_travel_hours",
                "transportation_cost_inr",
                "route_score",
                "route_rank"
            ]
        ].head(10).to_string(index=False)
    )

    print(f"\nTotal routes analyzed: {len(route_summary)}")
    print(f"Report saved: {report_path}")

    print("\n[SUCCESS] Rerouting analysis completed.")

    return {
        "routes_analyzed": len(route_summary),
        "best_route": (
            route_summary.iloc[0][
                "origin_city"
            ] + " -> " + route_summary.iloc[0][
                "destination_city"
            ]
        ),
        "report_path": str(report_path)
    }


def run():

    print("\n[REROUTING ANALYSIS] Starting...")

    results = rerouting_analysis()

    print("[REROUTING ANALYSIS] Stage completed.")

    return results


if __name__ == "__main__":
    run()
