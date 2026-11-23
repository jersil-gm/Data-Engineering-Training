import os
from datetime import datetime
import pandas as pd


DAILY_THRESHOLD_KWH = 10.0

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

INPUT_PATH = os.path.join(PROJECT_ROOT, "data", "large_sensor_logs.csv")
REPORT_DIR = os.path.join(BASE_DIR, "reports")


def write_log(log_path, message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    with open(log_path, "a", encoding="utf-8") as log_file:
        log_file.write(line + "\n")


def main():
    os.makedirs(REPORT_DIR, exist_ok=True)
    run_date = datetime.now().strftime("%Y-%m-%d")

    report_filename = f"weekly_energy_alerts_{run_date}.csv"
    log_filename = f"pipeline_run_{run_date}.log"

    report_path = os.path.join(REPORT_DIR, report_filename)
    log_path = os.path.join(REPORT_DIR, log_filename)

    if os.path.exists(log_path):
        os.remove(log_path)

    write_log(log_path, "Starting weekly smart home energy pipeline.")

    if not os.path.exists(INPUT_PATH):
        write_log(log_path, f"ERROR: Input dataset not found at {INPUT_PATH}")
        return

    df = pd.read_csv(INPUT_PATH)
    raw_count = len(df)
    write_log(log_path, f"Loaded {raw_count} raw sensor records.")

    # Clean timestamps and energy values
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["energy_kwh"] = pd.to_numeric(df["energy_kwh"], errors="coerce").fillna(0.0)
    df = df.dropna(subset=["timestamp", "device_id"])
    df["usage_date"] = df["timestamp"].dt.date

    # Check for silent or offline sensors reporting zero usage
    zero_readings = len(df[df["energy_kwh"] == 0.0])
    if zero_readings > 0:
        write_log(log_path, f"NOTE: {zero_readings} records show 0.0 kWh (verify offline or standby devices).")

    # Aggregate daily total kWh per device
    group_cols = ["usage_date", "device_id"]
    if "device_type" in df.columns:
        group_cols.append("device_type")
    if "room_id" in df.columns:
        group_cols.append("room_id")

    daily_summary = (
        df.groupby(group_cols, as_index=False)["energy_kwh"]
        .sum()
        .rename(columns={"energy_kwh": "daily_total_kwh"})
    )
    daily_summary["daily_total_kwh"] = daily_summary["daily_total_kwh"].round(3)

    checked_rows = len(daily_summary)
    write_log(log_path, f"Aggregated into {checked_rows} device-day records.")

    # Filter device-days exceeding the daily threshold
    alerts_df = daily_summary[daily_summary["daily_total_kwh"] > DAILY_THRESHOLD_KWH].copy()
    alerts_df["threshold_kwh"] = DAILY_THRESHOLD_KWH
    alerts_df["excess_kwh"] = (alerts_df["daily_total_kwh"] - DAILY_THRESHOLD_KWH).round(3)
    alerts_df = alerts_df.sort_values(by="daily_total_kwh", ascending=False)

    flagged_rows = len(alerts_df)
    unique_devices = alerts_df["device_id"].nunique() if flagged_rows > 0 else 0

    alerts_df.to_csv(report_path, index=False)

    write_log(log_path, f"Threshold check (> {DAILY_THRESHOLD_KWH} kWh/day): {flagged_rows} rows flagged across {unique_devices} unique devices.")
    write_log(log_path, f"Saved report file: {report_filename}")
    write_log(log_path, "Pipeline run completed successfully.")


if __name__ == "__main__":
    main()
