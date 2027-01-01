from mlflow_tracking import log_run
from pathlib import Path
import duckdb
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT / "civicpulse.duckdb"
OUTPUT_PATH = PROJECT / "outputs" / "baseline_14_day_forecast.csv"

con = duckdb.connect(str(DB_PATH), read_only=True)

daily = con.execute("""
    SELECT
        summary_date,
        site_id,
        category_id,
        opened
    FROM daily_summary
""").fetchdf()

con.close()

daily["summary_date"] = pd.to_datetime(daily["summary_date"])

# Use the latest available date as the forecast starting point.
last_date = daily["summary_date"].max()

# Create all site and category combinations.
groups = daily[["site_id", "category_id"]].drop_duplicates()

future_dates = pd.date_range(
    start=last_date + pd.Timedelta(days=1),
    periods=14,
    freq="D"
)

forecast_rows = []

for row in groups.itertuples(index=False):
    site_id = row.site_id
    category_id = row.category_id

    history = daily[
        (daily["site_id"] == site_id) &
        (daily["category_id"] == category_id)
    ].set_index("summary_date")["opened"]

    for forecast_date in future_dates:
        previous_week_date = forecast_date - pd.Timedelta(days=7)
        value = history.get(previous_week_date, 0)

        forecast_rows.append({
            "forecast_date": forecast_date.date(),
            "site_id": site_id,
            "category_id": category_id,
            "forecast_opened": int(value),
            "baseline_date": previous_week_date.date()
        })

forecast = pd.DataFrame(forecast_rows)

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
forecast.to_csv(OUTPUT_PATH, index=False)

print("Baseline forecast created successfully.")
print("Forecast dates:", forecast["forecast_date"].min(),
      "to", forecast["forecast_date"].max())
print("Rows:", len(forecast))
print("Missing values:", forecast.isna().sum().sum())
print("Negative forecasts:", (forecast["forecast_opened"] < 0).sum())
print("Output:", OUTPUT_PATH)

# AUTOMATIC MLFLOW LOGGING
log_run(
    run_name="baseline_14_day_forecast",
    params={
        "model": "seasonal_naive",
        "method": "same_weekday_previous_week",
        "forecast_horizon_days": 14,
        "forecast_start": str(forecast["forecast_date"].min()),
        "forecast_end": str(forecast["forecast_date"].max())
    },
    metrics={
        "forecast_rows": len(forecast),
        "forecast_total": float(forecast["forecast_opened"].sum()),
        "site_groups": int(forecast["site_id"].nunique()),
        "category_groups": int(forecast["category_id"].nunique())
    },
    artifact_paths=[OUTPUT_PATH]
)
