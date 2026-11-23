import os
import logging
from datetime import datetime
import pandas as pd


def run_automated_analysis():
    # 1. Resolve paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.dirname(script_dir)
    input_file = os.path.join(base_dir, "data", "expenses.csv")
    reports_dir = os.path.join(script_dir, "reports")
    os.makedirs(reports_dir, exist_ok=True)

    # Date-stamped filenames so historical weekly/monthly runs are never overwritten
    run_date = datetime.now().strftime("%Y-%m-%d")
    report_filename = f"monthly_expense_report_{run_date}.csv"
    log_filename = f"pipeline_run_{run_date}.log"

    output_csv_path = os.path.join(reports_dir, report_filename)
    output_log_path = os.path.join(reports_dir, log_filename)

    # 2. Configure run logger (writes to both console and .log file)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(output_log_path, mode="w", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )

    logging.info("Starting Automated Monthly Expense Analysis Pipeline...")
    logging.info(f"Loading input dataset: {input_file}")

    # 3. Load and standardize dataset
    df = pd.read_csv(input_file)
    df["amount"] = df["amount"].replace(r"[\$,]", "", regex=True).astype(float)
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M").astype(str)

    total_transactions = len(df)
    logging.info(f"Total expense transactions loaded: {total_transactions}")

    # 4. Centralized user thresholds (single place to update limits)
    user_thresholds = {
        1: {"username": "jersil", "threshold": 260.00},
        2: {"username": "alex", "threshold": 1250.00},
    }

    # 5. Aggregate monthly spend per user
    monthly_summary = (
        df.groupby(["user_id", "month"], as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "total_monthly_spend"})
        .sort_values(by=["month", "user_id"])
    )

    results = []
    flagged_records = 0
    flagged_users = set()

    for _, row in monthly_summary.iterrows():
        uid = int(row["user_id"])
        month = row["month"]
        spend = float(row["total_monthly_spend"])

        user_info = user_thresholds.get(uid, {"username": f"user_{uid}", "threshold": 500.00})
        username = user_info["username"]
        threshold = user_info["threshold"]
        savings = threshold - spend
        utilization_pct = (spend / threshold) * 100 if threshold > 0 else 0.0

        # Identify highest spending category for this user & month
        user_month_df = df[(df["user_id"] == uid) & (df["month"] == month)]
        top_category = (
            user_month_df.groupby("category")["amount"].sum().idxmax()
            if not user_month_df.empty else "N/A"
        )

        if spend > threshold:
            status = "SAVINGS ALERT: Threshold Exceeded"
            flagged_records += 1
            flagged_users.add(username)
            logging.warning(
                f"[SAVINGS ALERT] Month: {month} | User: {username} (ID: {uid}) | "
                f"Spent: ${spend:,.2f} vs Threshold: ${threshold:,.2f} "
                f"({utilization_pct:.1f}% used) | Top Category: {top_category}"
            )
        else:
            status = "OK: Within Budget"
            logging.info(
                f"[OK] Month: {month} | User: {username} (ID: {uid}) | "
                f"Spent: ${spend:,.2f} vs Threshold: ${threshold:,.2f} "
                f"({utilization_pct:.1f}% used)"
            )

        results.append({
            "user_id": uid,
            "username": username,
            "month": month,
            "total_monthly_spend": round(spend, 2),
            "monthly_threshold": round(threshold, 2),
            "savings": round(savings, 2),
            "budget_utilization_pct": round(utilization_pct, 1),
            "top_spending_category": top_category,
            "alert_status": status
        })

    # 6. Export date-stamped CSV report
    report_df = pd.DataFrame(results)
    report_df.to_csv(output_csv_path, index=False)

    logging.info(f"Summary records evaluated: {len(monthly_summary)}")
    logging.info(f"Flagged monthly records: {flagged_records} across {len(flagged_users)} unique user(s)")
    logging.info(f"Report saved successfully: {report_filename}")
    logging.info("Pipeline execution completed.")


if __name__ == "__main__":
    run_automated_analysis()
