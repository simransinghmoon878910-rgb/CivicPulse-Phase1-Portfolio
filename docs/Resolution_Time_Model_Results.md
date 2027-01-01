# Release 2.0 ? Resolution-Time Model Results

## Objective

Develop an experimental model to estimate service request resolution time
using historical completed requests.

## Data and method

- Source: CivicPulse DuckDB warehouse.
- Completed historical requests: 22,408.
- Training requests: 17,926.
- Testing requests: 4,482.
- Split: chronological 80/20.
- Target: actual recorded resolution hours.
- Inputs: site, category, priority, request hour, weekday and month.
- Personal information is not used as a model input.

## Model comparison

| Model | Test MAE (hours) | Test RMSE (hours) |
|---|---:|---:|
| Priority median baseline | 26.232 | 79.193 |
| Original Random Forest | 27.225 | 70.910 |
| Log-transformed Random Forest | 24.757 | 74.610 |

The log-transformed Random Forest achieved the lowest MAE.
Its MAE was approximately 5.62% lower than the priority-median baseline.

## Performance observations

The log-transformed model achieved lower MAE than the baseline
for P1, P2 and P3 requests.

It also performed better for requests taking 3?7 days and over 7 days.
However, it performed slightly worse for requests completed within
24 hours.

## Limitations

- This is an initial experimental model, not a production-ready system.
- Predictions are estimates and must not replace operational decisions.
- Performance should be monitored across sites, categories and priorities.
- Long-duration requests can still have substantial prediction errors.
- Further validation on a later unseen period is recommended.
- The model does not use technician availability, weather or external data.

## Output files

- `outputs/r2_resolution_model_metrics.csv`
- `outputs/r2_resolution_model_predictions.csv`
- `outputs/r2_resolution_model_feature_importance.csv`

## Current status

Initial model training and chronological testing completed.
The log-transformed Random Forest is retained as the best experimental
candidate based on MAE. Further validation is pending.
