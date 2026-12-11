# Automated Sensor Data Ingestion & Anomaly Detection Pipeline

An end-to-end batch ETL and unsupervised machine learning pipeline built with **Python**, **Pandas**, **SQLite**, **Parquet**, and **Scikit-learn (Isolation Forest)**. It ingests noisy compressor telemetry, validates and stores clean time-series records in SQL and Parquet formats, and flags anomalous equipment behavior automatically.

## Pipeline Architecture
```mermaid
flowchart LR
    Raw[Raw SCADA / Sensor Telemetry] --> Clean[Pandas Cleaning &<br/>Null Imputation]
    Clean --> Parquet[(Parquet Archive)]
    Clean --> SQLite[(SQLite Warehouse<br/>sensor_readings)]
    SQLite -->|SQL Query + Rolling Features| Model[Isolation Forest<br/>Anomaly Detector]
    Model -->|Flagged Alerts| Alerts[(SQLite Table<br/>detected_anomalies)]
```

## Key Engineering Highlights
* **Automated Data Quality Checks:** Deduplicates timestamps, forward-fills missing sensor readings, and enforces `pytest` data-integrity tests before warehouse writes.
* **Dual Storage Layer (SQL + Parquet):** Writes analytical telemetry to SQLite for structured SQL querying alongside compressed columnar Parquet files.
* **Unsupervised Anomaly Detection:** Engineers per-unit rolling window features and applies an Isolation Forest model to flag high-vibration and thermal anomalies without requiring labeled failure histories.
* **Scheduled Automation:** Configured via GitHub Actions (`cron` schedule + CI) to test and execute the pipeline automatically.

## Quickstart
```bash
pip install -e ".[dev]"
pytest -v
python -m src.pipeline.main
```
