from mlflow_tracking import log_run
from pathlib import Path
import duckdb
import pandas as pd
import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT / "civicpulse.duckdb"
OUT = PROJECT / "outputs"
OUT.mkdir(exist_ok=True)

# Six chronological 14-day test periods.
ORIGINS = [
    "2026-08-08",
    "2026-08-22",
    "2026-09-05",
    "2026-09-19",
    "2026-10-03",
    "2026-10-17",
]

HORIZON = 14

if not DB_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DB_PATH}")

con = duckdb.connect(str(DB_PATH), read_only=True)

daily = con.execute("""
    SELECT
        summary_date,
        site_id,
        category_id,
        SUM(opened) AS actual_opened
    FROM daily_summary
    WHERE summary_date <= DATE '2026-10-31'
    GROUP BY summary_date, site_id, category_id
""").df()

sites = con.execute("""
    SELECT site_id, site_name FROM dim_site
""").df()

categories = con.execute("""
    SELECT category_id, category_name FROM dim_category
""").df()

con.close()

daily["summary_date"] = pd.to_datetime(daily["summary_date"])
daily["actual_opened"] = daily["actual_opened"].fillna(0)

# Create every site/category/date combination.
pairs = sites[["site_id"]].merge(
    categories[["category_id"]], how="cross"
)

actual_dates = pd.date_range(
    "2025-11-01", "2026-10-31", freq="D"
)

calendar = pd.DataFrame({"summary_date": actual_dates})

grid = pairs.merge(calendar, how="cross")

grid = grid.merge(
    daily,
    on=["summary_date", "site_id", "category_id"],
    how="left"
)

grid["actual_opened"] = grid["actual_opened"].fillna(0)

# Lookup actual historical counts by date, site and category.
lookup = daily.set_index(
    ["summary_date", "site_id", "category_id"]
)["actual_opened"]

all_folds = []

for fold_number, origin_text in enumerate(ORIGINS, start=1):
    origin = pd.Timestamp(origin_text)

    test_dates = pd.date_range(
        origin + pd.Timedelta(days=1),
        periods=HORIZON,
        freq="D"
    )

    fold = grid[grid["summary_date"].isin(test_dates)].copy()

    fold["origin_date"] = origin
    fold["fold"] = fold_number

    # Seasonal-naive forecast:
    # use the matching weekday from the latest available
    # historical week. Never use dates after the origin.
    fold["baseline_date"] = (
        fold["summary_date"] - pd.Timedelta(days=7)
    )

    while (fold["baseline_date"] > origin).any():
        mask = fold["baseline_date"] > origin
        fold.loc[mask, "baseline_date"] -= pd.Timedelta(days=7)

    keys = pd.MultiIndex.from_arrays([
        fold["baseline_date"],
        fold["site_id"],
        fold["category_id"]
    ])

    fold["forecast_opened"] = lookup.reindex(keys).to_numpy()
    fold["forecast_opened"] = (
        fold["forecast_opened"].fillna(0)
    )

    fold["absolute_error"] = (
        fold["actual_opened"] - fold["forecast_opened"]
    ).abs()

    fold["squared_error"] = (
        fold["actual_opened"] - fold["forecast_opened"]
    ) ** 2

    all_folds.append(fold)

result = pd.concat(all_folds, ignore_index=True)

# Add readable site and category names.
result = result.merge(sites, on="site_id", how="left")
result = result.merge(categories, on="category_id", how="left")

# Overall results.
overall = pd.DataFrame([{
    "folds": result["fold"].nunique(),
    "test_start": result["summary_date"].min().date(),
    "test_end": result["summary_date"].max().date(),
    "records": len(result),
    "MAE": result["absolute_error"].mean(),
    "RMSE": np.sqrt(result["squared_error"].mean()),
    "actual_total": result["actual_opened"].sum(),
    "forecast_total": result["forecast_opened"].sum()
}])

# Error by fold.
by_fold = result.groupby(
    ["fold", "origin_date"], as_index=False
).agg(
    records=("absolute_error", "size"),
    MAE=("absolute_error", "mean"),
    squared_error_mean=("squared_error", "mean"),
    actual_total=("actual_opened", "sum"),
    forecast_total=("forecast_opened", "sum")
)

by_fold["RMSE"] = np.sqrt(by_fold["squared_error_mean"])
by_fold = by_fold.drop(columns=["squared_error_mean"])

# Error by site.
by_site = result.groupby(
    ["site_id", "site_name"], as_index=False
).agg(
    records=("absolute_error", "size"),
    MAE=("absolute_error", "mean"),
    squared_error_mean=("squared_error", "mean")
)

by_site["RMSE"] = np.sqrt(by_site["squared_error_mean"])
by_site = by_site.drop(columns=["squared_error_mean"])

# Error by complaint category.
by_category = result.groupby(
    ["category_id", "category_name"], as_index=False
).agg(
    records=("absolute_error", "size"),
    MAE=("absolute_error", "mean"),
    squared_error_mean=("squared_error", "mean")
)

by_category["RMSE"] = np.sqrt(by_category["squared_error_mean"])
by_category = by_category.drop(columns=["squared_error_mean"])

# Validate the backtest.
assert result["fold"].nunique() == 6
assert result["summary_date"].max() <= pd.Timestamp("2026-10-31")
assert (result["baseline_date"] <= result["origin_date"]).all()
assert (result["actual_opened"] >= 0).all()
assert (result["forecast_opened"] >= 0).all()
assert result[[
    "actual_opened", "forecast_opened", "absolute_error"
]].notna().all().all()

assert not result.duplicated([
    "fold", "summary_date", "site_id", "category_id"
]).any()

# Save outputs.
result.to_csv(OUT / "rolling_origin_backtest_detail.csv", index=False)
by_fold.to_csv(OUT / "rolling_origin_backtest_by_fold.csv", index=False)
by_site.to_csv(OUT / "rolling_origin_backtest_by_site.csv", index=False)
by_category.to_csv(OUT / "rolling_origin_backtest_by_category.csv", index=False)
overall.to_csv(OUT / "rolling_origin_backtest_overall.csv", index=False)

print("\nROLLING-ORIGIN BACKTEST COMPLETED")
print("\nOVERALL RESULTS")
print(overall.to_string(index=False))

print("\nRESULTS BY FOLD")
print(by_fold.to_string(index=False))

print("\nVALIDATION")
print("Folds:", result["fold"].nunique())
print("Site groups:", result["site_id"].nunique())
print("Complaint categories:", result["category_id"].nunique())
print("Detail rows:", len(result))
print("Missing values:", result[[
    "actual_opened", "forecast_opened", "absolute_error"
]].isna().sum().sum())
print("Future-data leakage:", (result["baseline_date"] > result["origin_date"]).any())

print("\nOUTPUT FILES SAVED IN:", OUT)


# AUTOMATIC MLFLOW LOGGING
for fold_number, fold_data in result.groupby("fold"):
    log_run(
        run_name=f"rolling_origin_fold_{int(fold_number)}",
        params={
            "model": "seasonal_naive",
            "method": "fixed_origin_weekly_repeat",
            "forecast_horizon_days": 14,
            "fold": int(fold_number),
            "origin_date": str(fold_data["origin_date"].min().date())
        },
        metrics={
            "MAE": float(fold_data["absolute_error"].mean()),
            "RMSE": float(np.sqrt(fold_data["squared_error"].mean())),
            "actual_total": float(fold_data["actual_opened"].sum()),
            "forecast_total": float(fold_data["forecast_opened"].sum()),
            "records": len(fold_data)
        }
    )

log_run(
    run_name="rolling_origin_overall",
    params={
        "model": "seasonal_naive",
        "method": "fixed_origin_weekly_repeat",
        "forecast_horizon_days": 14,
        "number_of_folds": int(result["fold"].nunique())
    },
    metrics={
        "MAE": float(result["absolute_error"].mean()),
        "RMSE": float(np.sqrt(result["squared_error"].mean())),
        "actual_total": float(result["actual_opened"].sum()),
        "forecast_total": float(result["forecast_opened"].sum()),
        "records": len(result)
    },
    artifact_paths=[
        OUT / "rolling_origin_backtest_detail.csv",
        OUT / "rolling_origin_backtest_by_fold.csv",
        OUT / "rolling_origin_backtest_by_site.csv",
        OUT / "rolling_origin_backtest_by_category.csv",
        OUT / "rolling_origin_backtest_overall.csv"
    ]
)
