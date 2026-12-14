from datetime import timedelta

import pendulum
from airflow import DAG
from airflow.models import Variable
from airflow.operators.python import PythonOperator

from src.alerting import airflow_failure_callback
from src.pipeline import STEPS


def run(step):
    # Demo gagal: Admin > Variables > simulate_failure = nama task
    if Variable.get("simulate_failure", default_var="") == step:
        raise RuntimeError(f"kegagalan simulasi pada task {step}")
    return str(STEPS[step]())


with DAG(
    dag_id="air_quality_pipeline",
    start_date=pendulum.datetime(2026, 12, 1, tz="Asia/Jakarta"),
    schedule="0 6 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1, "retry_delay": timedelta(seconds=30),
                  "on_failure_callback": airflow_failure_callback},
    tags=["final-project"],
) as dag:
    previous = None
    for step in STEPS:
        task = PythonOperator(task_id=step, python_callable=run, op_args=[step])
        if previous:
            previous >> task
        previous = task
