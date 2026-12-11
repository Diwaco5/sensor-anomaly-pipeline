import pandas as pd
from src.pipeline.detect import run_anomaly_detection
from src.pipeline.ingest import clean_and_store, generate_raw_telemetry

def test_ingestion_removes_nulls(tmp_path):
    db_file = str(tmp_path / "test.db")
    parquet_file = str(tmp_path / "test.parquet")

    raw_df = generate_raw_telemetry(n_rows=50)
    assert raw_df.isna().sum().sum() > 0  # Confirm raw data has missing values

    clean_df = clean_and_store(raw_df, db_path=db_file, parquet_path=parquet_file)
    assert clean_df.isna().sum().sum() == 0  # Confirm all nulls are cleaned

def test_anomaly_detection_flags_spikes(tmp_path):
    db_file = str(tmp_path / "test.db")
    parquet_file = str(tmp_path / "test.parquet")

    raw_df = generate_raw_telemetry(n_rows=200)
    clean_and_store(raw_df, db_path=db_file, parquet_path=parquet_file)
    anomalies = run_anomaly_detection(db_path=db_file)

    assert len(anomalies) > 0
    assert anomalies["vibration_mm_s"].max() > 6.0
