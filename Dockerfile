FROM apache/airflow:2.10.5-python3.11
COPY requirements-airflow.txt /requirements.txt
RUN pip install --no-cache-dir --default-timeout=300 --retries 10 \
    "apache-airflow==2.10.5" -r /requirements.txt \
    -c https://raw.githubusercontent.com/apache/airflow/constraints-2.10.5/constraints-3.11.txt