FROM apache/airflow:3.4.1-python3.12

# Spark a besoin de Java
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends default-jre-headless \
    && rm -rf /var/lib/apt/lists/*

USER airflow
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir "apache-airflow==3.4.1" -r /requirements.txt
