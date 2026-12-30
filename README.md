# CivicPulse Phase 1 – Data Foundation and Service Analytics

## About the Project

CivicPulse is a project based on service request data for Aravali Estates Facility Services.

The main aim is to organise the data, understand service performance and show useful information through a dashboard.

## What the Project Includes

- Loading and checking data
- Creating a SQLite database
- Building a DuckDB data warehouse
- Analysing service requests using SQL
- Checking data quality and privacy
- Creating an interactive dashboard
- Preparing project reports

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

I worked on the data warehouse, SQL queries, service measures, data validation and testing. I also worked on the Streamlit dashboard to present the results using charts and tables.

## Project Files

- `load.py` – Loads and checks the data.
- `run_pipeline.py` – Runs the complete data pipeline.
- `src/` – Contains warehouse and validation code.
- `sql/` – Contains SQL queries.
- `tests/` – Contains project tests.
- `app.py` – Runs the dashboard.
- `public_dashboard.duckdb` – Database used by the dashboard.
- `docs/` – Project documents.
- `report/` – Project findings.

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

Place all 12 files in the main project folder. The files should follow this naming pattern:

`AEFS_requests_2025_11.csv` to `AEFS_requests_2026_10.csv`

These files contain private client data, so they are not included in this public repository.

After adding the files, run:

`python run_pipeline.py`

This will load the data, create the databases and run the final validation checks.

## How to Run Tests

To check the project, run:

`pytest -q`

## How to Open the Dashboard

The dashboard uses a separate database named `public_dashboard.duckdb`. Keep this file in the same folder as `app.py`.

Run:

`streamlit run app.py`

The dashboard database is separate from the warehouse database created by the pipeline.

## Data Privacy

Personal details such as resident names, mobile numbers and flat details are not included in the warehouse fact table.

The original CSV files and private databases should not be uploaded to a public GitHub repository.

## Current Limitations

Some contract details, such as penalty rates, monthly limits and response times, are still waiting for client confirmation. Final penalty calculations will be completed once these details are confirmed.

## Project Documentation

The following documents contain more details about the project:

- [Design Document](docs/design.md)
- [Measure Definitions](docs/measures.md)
- [Privacy and Pipeline Check](docs/PRIVACY_AND_PIPELINE_CHECK.md)
- [Project Findings](report/findings.md)
- [Warehouse Handover](src/WAREHOUSE_HANDOVER.md)

## Project Details

**Project:** CivicPulse Phase 1
**Internship:** LogicVeda – Data Science and Analytics
**Release:** 1.0.0
