# Smart Home Energy Usage Tracker

An end-to-end data engineering pipeline built to collect, clean, aggregate, and monitor smart home appliance energy consumption across multiple rooms and tariff zones.

## Project Architecture & Weekly Progression

| Week | Module | Tools & Stack | Key Deliverables |
| :--- | :--- | :--- | :--- |
| **Week 1** | Database Foundations | MySQL, MongoDB | Normalized relational schema (`devices`, `rooms`, `energy_logs`), CRUD scripts, daily room summary stored procedure, and indexed JSON sensor logs (`week-01-databases/`) |
| **Week 2** | Data Preprocessing | Python, Pandas, NumPy | Cleaning malformed timestamps/null readings and computing device-level and room-level usage statistics (`week-02-python-pandas/`) |
| **Week 3** | Distributed Processing | PySpark | Batch aggregation over large sensor logs comparing Peak vs. Off-Peak consumption and ranking top energy-consuming appliances (`week-03-pyspark/`) |
| **Week 4** | Cloud Lakehouse ETL | Databricks, Delta Lake, Spark SQL | Unity Catalog volume ingestion, automated daily/weekly Delta summary tables, and SQL queries identifying peak-hour energy savings opportunities (`week-04-databricks/`) |
| **Week 5** | CI/CD & Threshold Alerting | Azure DevOps, YAML, Python | Scheduled weekly Azure Pipelines workflow (`azure-pipelines.yml`), >10 kWh/day anomaly alerting script, run logs, and implementation guide (`week-05-devops-pipeline/`) |

## Repository Structure

```text
Smart_Home_energy_Tracker/
├── data/                        # Raw and cleaned smart home sensor datasets
├── week-01-databases/           # MySQL DDL/stored procedures & MongoDB scripts
├── week-02-python-pandas/       # Python data cleaning and room/device summaries
├── week-03-pyspark/             # PySpark peak vs. off-peak batch analytics
├── week-04-databricks/          # Databricks ETL notebook & summary CSV exports
├── week-05-devops-pipeline/     # Azure DevOps YAML, alert script & documentation
└── README.md