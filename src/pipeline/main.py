import logging
from src.pipeline.detect import run_anomaly_detection
from src.pipeline.ingest import clean_and_store, generate_raw_telemetry

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

def run_pipeline():
    logger.info("Step 1: Ingesting and cleaning raw sensor telemetry...")
    raw_df = generate_raw_telemetry()
    clean_df = clean_and_store(raw_df)
    logger.info(f"Stored {len(clean_df)} clean records to SQLite and Parquet.")

    logger.info("Step 2: Running SQL queries and Isolation Forest anomaly detection...")
    anomalies = run_anomaly_detection()
    logger.info(f"Pipeline complete! Flagged {len(anomalies)} equipment anomalies.")

if __name__ == "__main__":
    run_pipeline()
