# CivicPulse – Service Analytics Platform

CivicPulse is a service analytics project based on service request data for Aravali Estates Facility Services.

The project helps analyse service requests, completion times, site performance, and penalty exposure. Release 2.0 also introduces a 14-day service request volume forecast.

## Project Releases

### Release 1.0 – Data Foundation and Service Analytics

- Loading and validating monthly service request data.
- Building a SQLite database and DuckDB data warehouse.
- Analysing service requests using SQL.
- Measuring completion times and service performance.
- Creating a Streamlit dashboard.
- Checking data privacy and pipeline reliability.

### Release 2.0 – Forecasting

Release 2.0 adds an initial baseline forecast for service request volumes.

- Forecast period: 14 days.
- Coverage: 21 sites.
- Priorities: P1, P2 and P3.
- Forecast output: 882 records.
- Baseline replay MAE: approximately 0.716 requests.

The forecast is an initial baseline and can be improved with further testing.

A resolution-time prediction model is included in the design scope but has not yet been developed or tested.

## Requirements

- Python 3.12
- Git
- The 12 monthly AEFS request CSV files
- The AEFS targets CSV file

## Project Setup

1. Clone the repository:

```powershell
git clone https://github.com/karish2846-sudo/CivicPulse-Phase1.git
cd CivicPulse-Phase1
```

2. Create a virtual environment:

```powershell
py -3.12 -m venv .venv
```

3. Install the required packages:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

4. Place the 12 monthly CSV files and `AEFS_requests_targets.csv` in the project root folder.

These source files are provided separately and are not included in the public repository.

## Run the Pipeline

```powershell
.\.venv\Scripts\python.exe run_pipeline.py
```

The pipeline loads the source data, builds the warehouse, and runs validation.

## Run Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Forecast Files

Release 2.0 forecast-related files are available in:

**Source code**
- `src/forecast_r2.py`
- `src/validate_forecast_r2.py`

**Outputs**
- `outputs/r2_14_day_forecast.csv`
- `outputs/r2_baseline_replay.csv`
- `outputs/r2_daily_forecast_base.csv`

## Project Documents

- [Original Design Document](docs/design.md)
- [Release 2.0 Design Update](docs/Design_Update_v2.md)
- [Measure Definitions](docs/measures.md)
- [Privacy and Pipeline Check](docs/PRIVACY_AND_PIPELINE_CHECK.md)

## Dashboard

The Streamlit dashboard can be started using:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Data Privacy

Raw source files may contain personal information.

Do not upload raw CSV files, resident names, mobile numbers, or other personal details to the public repository.

The project keeps personal information out of the analytical warehouse outputs.

## Current Development Status

- Release 1.0 data foundation and analytics completed.
- Release 2.0 baseline forecasting implemented.
- Forecast validation completed.
- Resolution-time model remains planned work.
- Design update prepared; mentor/client approval is pending.
