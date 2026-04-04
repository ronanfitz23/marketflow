import logging

from airflow.decorators import dag, task
from airflow.operators.python import get_current_context
from datetime import datetime

from ingestion.pull_stock_data import load_to_s3, load_from_s3_to_rds


@dag(
    schedule="0 0 * * *",
    start_date=datetime(2024, 1, 1),
    catchup=False,
)
def market_flow_pipeline():

    @task
    def load_to_s3_task(ticker: str):
        context = get_current_context()
        logical_date = context["logical_date"]
        load_to_s3(ticker=ticker, date=logical_date)
        logging.info(msg="Data loaded to s3")

    @task
    def load_from_s3_to_rds_task(ticker: str):
        context = get_current_context()
        logical_date = context["logical_date"]
        load_from_s3_to_rds(ticker=ticker, date=logical_date)
        logging.info(msg="Data loaded to RDS")

    @task
    def trigger_dbt_task():
        context = get_current_context()
        logical_date = context["logical_date"]
        logging.info(f"DBT triggered for logical date: {logical_date}")

    s3_task = load_to_s3_task(ticker="AAPL")
    rds_task = load_from_s3_to_rds_task(ticker="AAPL")
    dbt_task = trigger_dbt_task()

    s3_task >> rds_task >> dbt_task


my_dag = market_flow_pipeline()
