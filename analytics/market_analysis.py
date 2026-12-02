
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "AtmoSync_Raw_Dataset"
OUTPUT_DIR = BASE_DIR / "reports" / "project_reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = DATA_DIR / "commodity_market_prices_raw.csv"


def market_analysis():

    print("\nLoading commodity market price data...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {INPUT_FILE}")

    market = pd.read_csv(INPUT_FILE)

    required_columns = [
        "commodity",
        "market_name",
        "city",
        "state",
        "price_date",
        "modal_price_inr_per_quintal"
    ]

    missing = [
        col for col in required_columns
        if col not in market.columns
    ]

    if missing:
        raise ValueError(f"Missing market columns: {missing}")

    # Convert price and date columns
    market["price_date"] = pd.to_datetime(
        market["price_date"], errors="coerce"
    )

    market["modal_price_inr_per_quintal"] = pd.to_numeric(
        market["modal_price_inr_per_quintal"],
        errors="coerce"
    )

    market = market.dropna(
        subset=[
            "commodity",
            "market_name",
            "modal_price_inr_per_quintal"
        ]
    )

    if market.empty:
        raise ValueError("No valid market price records available.")

    # Average price by commodity and market
    market_summary = market.groupby(
        ["commodity", "market_name", "city", "state"],
        as_index=False
    ).agg(
        average_price_inr_per_quintal=(
            "modal_price_inr_per_quintal", "mean"
        ),
        minimum_price_inr_per_quintal=(
            "modal_price_inr_per_quintal", "min"
        ),
        maximum_price_inr_per_quintal=(
            "modal_price_inr_per_quintal", "max"
        ),
        total_records=("modal_price_inr_per_quintal", "count")
    )

    # Cheapest market for each commodity
    cheapest_market = market_summary.loc[
        market_summary.groupby("commodity")[
            "average_price_inr_per_quintal"
        ].idxmin()
    ].copy()

    # Most expensive market for each commodity
    expensive_market = market_summary.loc[
        market_summary.groupby("commodity")[
            "average_price_inr_per_quintal"
        ].idxmax()
    ].copy()

    # Compare cheapest and expensive markets
    comparison = cheapest_market.merge(
        expensive_market,
        on="commodity",
        suffixes=("_cheapest", "_expensive")
    )

    comparison["price_difference_inr_per_quintal"] = (
        comparison["average_price_inr_per_quintal_expensive"]
        - comparison["average_price_inr_per_quintal_cheapest"]
    )

    comparison["price_difference_percentage"] = (
        comparison["price_difference_inr_per_quintal"]
        / comparison[
            "average_price_inr_per_quintal_cheapest"
        ].replace(0, pd.NA)
    ) * 100

    # Save reports
    market_summary.to_csv(
        OUTPUT_DIR / "market_price_summary.csv",
        index=False
    )

    cheapest_market.to_csv(
        OUTPUT_DIR / "cheapest_markets.csv",
        index=False
    )

    expensive_market.to_csv(
        OUTPUT_DIR / "expensive_markets.csv",
        index=False
    )

    comparison.to_csv(
        OUTPUT_DIR / "market_price_comparison.csv",
        index=False
    )

    print("\n" + "=" * 55)
    print("ATMOSYNC MARKET ANALYSIS")
    print("=" * 55)

    print("\nCheapest Markets:")
    print(cheapest_market.to_string(index=False))

    print("\nPrice Differences:")
    print(comparison.to_string(index=False))

    print("\n[SUCCESS] Market analysis completed.")

    return {
        "markets_analyzed": len(market_summary),
        "commodities_analyzed": int(
            market_summary["commodity"].nunique()
        ),
        "report_path": str(
            OUTPUT_DIR / "market_price_summary.csv"
        )
    }


def run():

    print("\n[MARKET ANALYSIS] Starting...")

    results = market_analysis()

    print("[MARKET ANALYSIS] Stage completed.")

    return results


if __name__ == "__main__":
    run()
