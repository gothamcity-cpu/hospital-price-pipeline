from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT = "/Users/gouthamtp/hospital-prices"
BQ = "hospital-prices-1221094328"
ENV = {"PATH": "__PATH__", "HOME": "/Users/gouthamtp"}

with DAG(
    dag_id="hospital_prices",
    start_date=datetime(2026, 12, 1),
    schedule="@weekly",
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
    tags=["portfolio"],
) as dag:
    check = BashOperator(
        task_id="check_raw_files",
        bash_command=f"cd {PROJECT} && ls raw/*/*/*.csv",
        env=ENV)
    pipeline = BashOperator(
        task_id="run_pipeline",
        bash_command=f"cd {PROJECT} && python pipeline.py",
        env=ENV)
    load = BashOperator(
        task_id="load_bigquery",
        bash_command=(f"cd {PROJECT} && bq --project_id={BQ} --location=US "
                      f"load --replace --source_format=PARQUET "
                      f"{BQ}:hospital.rates rates.parquet"),
        env=ENV)
    dbt = BashOperator(
        task_id="dbt_build",
        bash_command=(f"cd {PROJECT}/dbt && /Users/gouthamtp/dbt-env/bin/dbt "
                      f"build --project-dir . --profiles-dir ."),
        env=ENV)

    check >> pipeline >> load >> dbt
