from pathlib import Path
import math
import pandas as pd
import mlflow

PROJECT = Path(__file__).resolve().parents[1]
OUTPUTS = PROJECT / "outputs"

BASELINE_FILE = OUTPUTS / "baseline_14_day_forecast.csv"
BACKTEST_FILE = OUTPUTS / "rolling_origin_backtest_detail.csv"

# Store MLflow runs locally inside the project.
MLFLOW_DB = PROJECT / "mlflow.db"

mlflow.set_tracking_uri(f"sqlite:///{MLFLOW_DB.as_posix()}")
mlflow.set_experiment("CivicPulse Forecasting")

# Check required input files.
for file in [BASELINE_FILE, BACKTEST_FILE]:
    if not file.exists():
        raise FileNotFoundError(f"Required file not found: {file}")

baseline = pd.read_csv(BASELINE_FILE)
backtest = pd.read_csv(BACKTEST_FILE)

# Convert date columns.
baseline["forecast_date"] = pd.to_datetime(baseline["forecast_date"])
baseline["baseline_date"] = pd.to_datetime(baseline["baseline_date"])

backtest["summary_date"] = pd.to_datetime(backtest["summary_date"])
backtest["origin_date"] = pd.to_datetime(backtest["origin_date"])
backtest["baseline_date"] = pd.to_datetime(backtest["baseline_date"])

# 1. Log the 14-day baseline forecast.
# This is a future forecast, so actual accuracy cannot be calculated yet.
with mlflow.start_run(run_name="baseline_14_day_forecast"):
    mlflow.log_params({
        "model": "seasonal_naive",
        "method": "same_weekday_previous_week",
        "forecast_horizon_days": 14,
        "forecast_start": str(baseline["forecast_date"].min().date()),
        "forecast_end": str(baseline["forecast_date"].max().date())
    })

    mlflow.log_metrics({
        "forecast_rows": len(baseline),
        "forecast_total": float(baseline["forecast_opened"].sum()),
        "site_groups": int(baseline["site_id"].nunique()),
        "category_groups": int(baseline["category_id"].nunique())
    })

    mlflow.log_artifact(str(BASELINE_FILE))

    print("Logged: baseline 14-day forecast")

# 2. Log each rolling-origin fold separately.
for fold_number, fold_data in backtest.groupby("fold"):
    mae = fold_data["absolute_error"].mean()
    rmse = math.sqrt(fold_data["squared_error"].mean())

    with mlflow.start_run(run_name=f"rolling_origin_fold_{int(fold_number)}"):
        mlflow.log_params({
            "model": "seasonal_naive",
            "method": "fixed_origin_weekly_repeat",
            "forecast_horizon_days": 14,
            "fold": int(fold_number),
            "origin_date": str(fold_data["origin_date"].min().date()),
            "test_start": str(fold_data["summary_date"].min().date()),
            "test_end": str(fold_data["summary_date"].max().date())
        })

        mlflow.log_metrics({
            "MAE": float(mae),
            "RMSE": float(rmse),
            "actual_total": float(fold_data["actual_opened"].sum()),
            "forecast_total": float(fold_data["forecast_opened"].sum()),
            "records": len(fold_data)
        })

    print(f"Logged: rolling-origin fold {int(fold_number)}")

# 3. Log combined rolling-origin results.
overall_mae = backtest["absolute_error"].mean()
overall_rmse = math.sqrt(backtest["squared_error"].mean())

with mlflow.start_run(run_name="rolling_origin_overall"):
    mlflow.log_params({
        "model": "seasonal_naive",
        "method": "fixed_origin_weekly_repeat",
        "forecast_horizon_days": 14,
        "number_of_folds": int(backtest["fold"].nunique()),
        "test_start": str(backtest["summary_date"].min().date()),
        "test_end": str(backtest["summary_date"].max().date())
    })

    mlflow.log_metrics({
        "MAE": float(overall_mae),
        "RMSE": float(overall_rmse),
        "actual_total": float(backtest["actual_opened"].sum()),
        "forecast_total": float(backtest["forecast_opened"].sum()),
        "records": len(backtest)
    })

    mlflow.log_artifact(str(BACKTEST_FILE))

    # Log available site/category result files as artifacts.
    for filename in [
        "rolling_origin_backtest_by_fold.csv",
        "rolling_origin_backtest_by_site.csv",
        "rolling_origin_backtest_by_category.csv",
        "rolling_origin_backtest_overall.csv"
    ]:
        file_path = OUTPUTS / filename
        if file_path.exists():
            mlflow.log_artifact(str(file_path))

print("\nMLFLOW TRACKING COMPLETED")
print("Experiment: CivicPulse Forecasting")
print("Runs logged: 8")
print(f"Overall MAE: {overall_mae:.6f}")
print(f"Overall RMSE: {overall_rmse:.6f}")
print("Tracking database:", MLFLOW_DB)


