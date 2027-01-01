from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "civicpulse.duckdb"
OUTPUT_DIR = ROOT / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

if not DB_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DB_PATH}")


# 1. Load completed requests from the warehouse.
con = duckdb.connect(str(DB_PATH), read_only=True)

df = con.execute("""
    SELECT
        r.req_no,
        COALESCE(s.site_name, 'Unallocated') AS site_name,
        COALESCE(c.category_name, 'Unknown') AS category_name,
        COALESCE(p.priority_name, 'Unassigned') AS priority_name,
        r.raised_at,
        r.completed_at,
        r.resolution_hours
    FROM request_measures r
    LEFT JOIN dim_site s USING (site_id)
    LEFT JOIN dim_category c USING (category_id)
    LEFT JOIN dim_priority p USING (priority_id)
    WHERE r.completed_at IS NOT NULL
      AND r.resolution_hours IS NOT NULL
      AND r.resolution_hours >= 0
      AND r.raised_at IS NOT NULL
""").df()

con.close()

if len(df) < 10:
    raise ValueError("Not enough completed requests to train the model.")

# 2. Prepare categories and request-time features.
df["raised_at"] = pd.to_datetime(df["raised_at"])

df["site_name"] = df["site_name"].str.strip()
df["category_name"] = (
    df["category_name"].str.strip().str.upper()
)
df["priority_name"] = (
    df["priority_name"].str.strip().str.upper()
)

df["request_hour"] = df["raised_at"].dt.hour
df["request_day_of_week"] = df["raised_at"].dt.day_of_week
df["request_month"] = df["raised_at"].dt.month

# Keep zero-hour and long-duration records.
df = df.sort_values("raised_at").reset_index(drop=True)

categorical_features = [
    "site_name",
    "category_name",
    "priority_name",
]

numeric_features = [
    "request_hour",
    "request_day_of_week",
    "request_month",
]

features = categorical_features + numeric_features
target = "resolution_hours"

# 3. Chronological 80/20 split.
split_index = int(len(df) * 0.80)

train = df.iloc[:split_index].copy()
test = df.iloc[split_index:].copy()

if train.empty or test.empty:
    raise ValueError("Training or testing data is empty.")

X_train = train[features]
X_test = test[features]

y_train = train[target]
y_test = test[target]

# 4. Baseline: median training resolution time by priority.
priority_medians = train.groupby("priority_name")[target].median()
overall_median = train[target].median()

baseline_predictions = (
    test["priority_name"]
    .map(priority_medians)
    .fillna(overall_median)
    .to_numpy()
)

# 5. Build and train the original Random Forest.
def create_model():
    return Pipeline([
        ("preprocessor", ColumnTransformer(
            transformers=[
                (
                    "categories",
                    Pipeline([
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("encoder", OneHotEncoder(handle_unknown="ignore")),
                    ]),
                    categorical_features,
                ),
                (
                    "numbers",
                    Pipeline([
                        ("imputer", SimpleImputer(strategy="median")),
                    ]),
                    numeric_features,
                ),
            ]
        )),
        (
            "regressor",
            RandomForestRegressor(
                n_estimators=200,
                min_samples_leaf=5,
                random_state=42,
                n_jobs=-1,
            ),
        ),
    ])

print("\nTraining original Random Forest...")
model = create_model()
model.fit(X_train, y_train)
model_predictions = np.maximum(model.predict(X_test), 0)

# 6. Train another Random Forest using log-transformed target.
print("\nTraining log-transformed Random Forest...")
log_model = create_model()
log_model.fit(X_train, np.log1p(y_train))

log_predictions = np.expm1(log_model.predict(X_test))
log_predictions = np.maximum(log_predictions, 0)

# 6. Evaluate both methods.
results = []

for name, predictions in [
    ("Priority median baseline", baseline_predictions),
    ("Original Random Forest", model_predictions),
    ("Log-transformed Random Forest", log_predictions),
]:
    results.append({
        "model": name,
        "test_requests": len(test),
        "MAE_hours": round(mean_absolute_error(y_test, predictions), 3),
        "RMSE_hours": round(
            np.sqrt(mean_squared_error(y_test, predictions)), 3
        ),
    })

metrics = pd.DataFrame(results)

# 7. Save predictions without personal information.
predictions_df = pd.DataFrame({
    "site_name": test["site_name"].to_numpy(),
    "category_name": test["category_name"].to_numpy(),
    "priority_name": test["priority_name"].to_numpy(),
    "raised_at": test["raised_at"].to_numpy(),
    "actual_resolution_hours": y_test.to_numpy(),
    "baseline_prediction_hours": np.round(baseline_predictions, 2),
    "model_prediction_hours": np.round(model_predictions, 2),
    "log_model_prediction_hours": np.round(log_predictions, 2),
})

metrics.to_csv(
    OUTPUT_DIR / "r2_resolution_model_metrics.csv",
    index=False,
)

predictions_df.to_csv(
    OUTPUT_DIR / "r2_resolution_model_predictions.csv",
    index=False,
)

# 8. Save feature importance.
feature_names = (
    model.named_steps["preprocessor"].get_feature_names_out()
)

importance = log_model.named_steps["regressor"].feature_importances_

importance_df = pd.DataFrame({
    "feature": feature_names,
    "importance": importance,
}).sort_values("importance", ascending=False)

importance_df.to_csv(
    OUTPUT_DIR / "r2_resolution_model_feature_importance.csv",
    index=False,
)

# 9. Display results.
print("\n--- RESOLUTION MODEL RESULTS ---")
print(metrics.to_string(index=False))

print("\n--- DATA SPLIT ---")
print("Training requests:", len(train))
print("Testing requests:", len(test))
print("Training raised dates:", train["raised_at"].min(), "to", train["raised_at"].max())
print("Testing raised dates:", test["raised_at"].min(), "to", test["raised_at"].max())

print("\n--- TOP 10 IMPORTANT FEATURES ---")
print(importance_df.head(10).to_string(index=False))

print("\n--- OUTPUT FILES ---")
print("outputs/r2_resolution_model_metrics.csv")
print("outputs/r2_resolution_model_predictions.csv")
print("outputs/r2_resolution_model_feature_importance.csv")

print("\nModel training and evaluation completed.")
