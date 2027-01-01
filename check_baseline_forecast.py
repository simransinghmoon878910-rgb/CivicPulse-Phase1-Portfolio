import duckdb
import pandas as pd

con = duckdb.connect("civicpulse.duckdb", read_only=True)

forecast = pd.read_csv("outputs/baseline_14_day_forecast.csv")
forecast["forecast_date"] = pd.to_datetime(forecast["forecast_date"])
forecast["baseline_date"] = pd.to_datetime(forecast["baseline_date"])

actual = con.execute("""
    SELECT summary_date, site_id, category_id, opened
    FROM daily_summary
""").fetchdf()

con.close()

actual["summary_date"] = pd.to_datetime(actual["summary_date"])

check = forecast.merge(
    actual,
    left_on=["baseline_date", "site_id", "category_id"],
    right_on=["summary_date", "site_id", "category_id"],
    how="left"
)

check["opened"] = check["opened"].fillna(0)

# Compare forecast with the previous week's actual count.
check["match"] = check["forecast_opened"] == check["opened"]

print("TOTAL FORECAST ROWS:", len(forecast))
print("CORRECT FORECASTS:", check["match"].sum())
print("INCORRECT FORECASTS:", (~check["match"]).sum())
print("DUPLICATE ROWS:", forecast.duplicated(
    ["forecast_date", "site_id", "category_id"]
).sum())
print("FORECAST DATES:", forecast["forecast_date"].nunique())
print("MISSING VALUES:", forecast.isna().sum().sum())

print("\nFORECAST DATE RANGE:")
print(forecast["forecast_date"].min(), "to",
      forecast["forecast_date"].max())

if check["match"].all() and forecast["forecast_date"].nunique() == 14:
    print("\nPASS: Baseline forecast validation successful.")
else:
    print("\nFAIL: Please investigate the mismatches.")