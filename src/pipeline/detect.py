import sqlite3
import pandas as pd
from sklearn.ensemble import IsolationForest

def run_anomaly_detection(db_path: str = "data/telemetry.db") -> pd.DataFrame:
    """Queries telemetry via SQL, builds rolling features, and flags equipment anomalies."""
    # 1. Read data using a clean SQL query
    query = """
    SELECT timestamp, unit_id, suction_pressure_psi, discharge_temp_f, vibration_mm_s
    FROM sensor_readings
    ORDER BY unit_id, timestamp
    """
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(query, conn)

    # 2. Engineer rolling window features per equipment unit
    df["rolling_temp_mean"] = (
        df.groupby("unit_id")["discharge_temp_f"]
        .transform(lambda s: s.rolling(window=3, min_periods=1).mean())
    )

    # 3. Train Isolation Forest to detect abnormal operating states
    feature_cols = ["suction_pressure_psi", "discharge_temp_f", "vibration_mm_s", "rolling_temp_mean"]
    model = IsolationForest(contamination=0.03, random_state=42)

    # IsolationForest returns -1 for anomalies and 1 for normal readings
    preds = model.fit_predict(df[feature_cols])
    df["is_anomaly"] = (preds == -1).astype(int)

    # 4. Save flagged anomalies back to a separate SQL table
    anomalies = df[df["is_anomaly"] == 1].copy()
    with sqlite3.connect(db_path) as conn:
        anomalies.to_sql("detected_anomalies", conn, if_exists="replace", index=False)

    return anomalies
