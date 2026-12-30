# CivicPulse – Service Analytics Platform

## About the Project

CivicPulse is a data analytics project based on service request data for Aravali Estates Facility Services.

The main aim is to organise service request data, understand service performance, analyse historical trends and present useful insights through an interactive dashboard.

## Project Releases

### Release 1.0 – Data Foundation and Service Analytics

- Loading and checking source data
- Creating a SQLite database
- Building a DuckDB data warehouse
- Analysing service requests using SQL
- Checking data quality and privacy
- Creating an interactive dashboard
- Preparing project reports and service measures

### Release 2.0 – Forecasting and Predictive Analytics

- Preparing daily historical data for forecasting
- Building a baseline forecasting approach
- Evaluating forecasts against historical actual requests
- Comparing forecasting methods
- Generating a 14-day forecast for November 1–14, 2026
- Validating forecast outputs for missing values, negative values and duplicate records

The initial baseline forecast uses historical request patterns. Further model development and evaluation can improve forecasting in future releases.

## Tools Used

- Python
- SQL
- SQLite
- DuckDB
- Pandas
- Streamlit
- Plotly
- Pytest

## My Work

I worked on the data warehouse, SQL queries, service measures, data validation and testing. I also worked on the Streamlit dashboard to present results using charts and tables.

For Release 2.0, I worked on preparing forecasting data, evaluating baseline forecasting methods, generating forecast outputs and validating the results.

## Project Files

- `load.py` – Loads and checks the data.
- `run_pipeline.py` – Runs the data pipeline.
- `src/` – Contains warehouse, validation and forecasting code.
- `sql/` – Contains SQL queries.
- `tests/` – Contains project tests.
- `app.py` – Runs the dashboard.
- `public_dashboard.duckdb` – Database used by the dashboard.
- `outputs/` – Contains forecasting datasets and results.
- `docs/` – Project documents.
- `report/` – Project findings.

## Release 2.0 Forecast Validation

The initial 14-day forecast contains:

- 882 forecast records
- 21 sites
- 3 priority categories
- 14 forecast days
- No missing forecast values
- No negative forecast values
- No duplicate site-priority-date records

The baseline replay evaluation produced an overall Mean Absolute Error (MAE) of approximately 0.716 requests.

These results represent an initial baseline evaluation and should not be treated as a guarantee of future forecast accuracy.

## How to Set Up the Project

The project was tested using Python 3.12.

1. Clone the GitHub repository.
2. Open the project folder in PowerShell.
3. Create a virtual environment:

`python -m venv .venv`

4. Activate it:

`.venv\Scripts\Activate.ps1`

5. Install the required packages:

`pip install -r requirements.txt`

## How to Run the Pipeline

The project uses 12 monthly CSV files from November 2025 to October 2026.

Place all 12 source files in the main project folder. The files should follow this naming pattern:

`AEFS_requests_2025_11.csv` to `AEFS_requests_2026_10.csv`

These files contain private client data and are not included in this public repository.

After adding the files, run:

`python run_pipeline.py`

## How to Run Forecasting

Run the baseline forecast:

`python src/forecast_r2.py`

Validate the forecast:

`python src/validate_forecast_r2.py`

The generated forecast is saved in:

`outputs/r2_14_day_forecast.csv`

## How to Run Tests

To check the project, run:

`pytest -q`

## How to Open the Dashboard

The dashboard uses a separate database named `public_dashboard.duckdb`.

Run:

`streamlit run app.py`

The dashboard database is separate from the warehouse database created by the pipeline.

## Data Privacy

Personal details such as resident names, mobile numbers and flat details are not included in the warehouse fact table.

Original CSV files and private databases should not be uploaded to a public GitHub repository.

## Current Limitations

Some contract details, such as penalty rates, monthly limits and response times, are still awaiting client confirmation. Final penalty calculations will be completed once these details are confirmed.

Release 2.0 currently uses a baseline forecasting method. Further forecasting evaluation and model improvements remain future development areas.

## Project Documentation

- [Design Document](docs/design.md)
- [Measure Definitions](docs/measures.md)
- [Privacy and Pipeline Check](docs/PRIVACY_AND_PIPELINE_CHECK.md)
- [Project Findings](report/findings.md)
- [Warehouse Handover](src/WAREHOUSE_HANDOVER.md)

## Project Details

**Project:** CivicPulse – Service Analytics Platform  
**Internship:** LogicVeda – Data Science and Analytics  
**Release:** 2.0  
**Repository:** CivicPulse-Phase1