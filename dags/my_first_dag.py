from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

import json
import logging
import os
import sqlite3
import urllib.request

default_args = {
    'owner': 'sofia',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=3),
}

dag = DAG(
    'currency_etl',
    default_args=default_args,
    description='Курс доллара из API в SQLite',
    schedule=timedelta(minutes=3),
    catchup=False,
)

DB_PATH = '/opt/airflow/data/currency.db'


def etl_currency():
    # 1. EXTRACT: получаем курс через urllib (встроенный модуль)
    url = 'https://api.exchangerate-api.com/v4/latest/USD'
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode())
        rate = data['rates']['RUB']

    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    logging.info(f"Курс доллара: {rate} ₽")

    # 2. LOAD: сохраняем в SQLite (папка смонтирована как volume — данные не теряются)
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usd_rates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            rate REAL
        )
    ''')

    cursor.execute('INSERT INTO usd_rates (timestamp, rate) VALUES (?, ?)', (timestamp, rate))
    conn.commit()

    cursor.execute('SELECT COUNT(*) FROM usd_rates')
    count = cursor.fetchone()[0]
    logging.info(f"Всего записей в базе: {count}")

    conn.close()


task = PythonOperator(
    task_id='etl_currency_task',
    python_callable=etl_currency,
    dag=dag,
)
