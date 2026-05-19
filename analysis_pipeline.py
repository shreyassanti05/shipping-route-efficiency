"""
Analysis Pipeline - End-to-end data processing and KPI generation.
Produces cleaned data and output CSVs.
"""
import os
import pandas as pd
from utils.preprocessing import load_data, clean_data, add_state_abbreviations
from utils.feature_engineering import engineer_all_features
from utils.kpi_calculations import route_kpis, state_kpis, ship_mode_kpis, best_routes, worst_routes, overall_kpis


def run_pipeline():
    """Run the complete analysis pipeline."""
    print("=" * 60)
    print("Nassau Candy - Shipping Route Efficiency Analysis Pipeline")
    print("=" * 60)

    # 1. Load data
    print("\n[1/6] Loading dataset...")
    df = load_data()
    print(f"   Loaded {len(df)} records")

    # 2. Clean data
    print("[2/6] Cleaning data...")
    df = clean_data(df)
    print(f"   After cleaning: {len(df)} records")

    # 3. Add state abbreviations
    print("[3/6] Adding state abbreviations...")
    df = add_state_abbreviations(df)

    # 4. Feature engineering
    print("[4/6] Engineering features...")
    df = engineer_all_features(df)
    print(f"   Features added: Lead Time, Delayed, Factory, Route, Risk Score, etc.")

    # 5. Save cleaned data
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/cleaned_data.csv", index=False)
    print(f"   Saved cleaned data: data/cleaned_data.csv")

    # 6. Calculate KPIs and export
    print("[5/6] Calculating KPIs...")
    os.makedirs("outputs", exist_ok=True)

    r_kpis = route_kpis(df)
    r_kpis.to_csv("outputs/route_analysis.csv", index=False)

    top = best_routes(r_kpis, 10)
    top.to_csv("outputs/top_routes.csv", index=False)

    bottom = worst_routes(r_kpis, 10)
    bottom.to_csv("outputs/worst_routes.csv", index=False)

    s_kpis = state_kpis(df)
    s_kpis.to_csv("outputs/state_analysis.csv", index=False)

    sm_kpis = ship_mode_kpis(df)
    sm_kpis.to_csv("outputs/ship_mode_analysis.csv", index=False)

    # 7. Print summary
    print("[6/6] Summary:")
    summary = overall_kpis(df)
    for key, val in summary.items():
        print(f"   {key}: {val}")

    print("\n[DONE] Pipeline complete! Outputs saved to outputs/ directory.")
    return df


if __name__ == "__main__":
    run_pipeline()
