import os
import sqlite3
import numpy as np
import pandas as pd

def generate_raw_telemetry(n_rows: int = 200, seed: int = 42) -> pd.DataFrame:
    """Simulates messy industrial sensor telemetry with missing values and anomalies."""
    np.random.seed(seed)
    timestamps = pd.date_range("2026-12-10 00:00:00", periods=n_rows, freq="5min")

    df = pd.DataFrame({
        "timestamp": timestamps.astype(str),
        "unit_id": np.random.choice(["COMP-101", "COMP-102"], size=n_rows),
        "suction_pressure_psi": np.random.normal(65.0, 3.0, size=n_rows),
        "discharge_temp_f": np.random.normal(190.0, 6.0, size=n_rows),
        "vibration_mm_s": np.random.normal(1.8, 0.3, size=n_rows),
    })

    if n_rows >= 15:
        df.loc[10:14, "suction_pressure_psi"] = np.nan

    if n_rows >= 200:
        df.loc[[50, 110, 165, 190], "vibration_mm_s"] = [6.8, 7.2, 6.5, 8.1]
        df.loc[[50, 110, 165, 190], "discharge_temp_f"] = [235.0, 242.0, 230.0, 250.0]

    return df

def clean_and_store(raw_df: pd.DataFrame, db_path: str = "data/telemetry.db", parquet_path: str = "data/clean_telemetry.parquet") -> pd.DataFrame:
    """Cleans sensor data, saves to Parquet, and writes to a SQLite database."""
    # Automatically create output folders if they don't exist
    os.makedirs(os.path.dirname(parquet_path) or ".", exist_ok=True)
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)

    df = raw_df.copy()
    df = df.drop_duplicates(subset=["timestamp", "unit_id"])
    df = df.ffill().bfill()

    df.to_parquet(parquet_path, index=False)

    with sqlite3.connect(db_path) as conn:
        df.to_sql("sensor_readings", conn, if_exists="replace", index=False)

    return df
