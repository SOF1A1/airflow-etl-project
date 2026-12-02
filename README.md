# ETL-пайплайн курса валют (USD/RUB)

Автоматический ETL-пайплайн на **Apache Airflow**: каждые 3 минуты забирает курс доллара из публичного API и сохраняет его в **SQLite**. Всё запускается в **Docker**.

## Стек

- **Python 3.12**
- **Apache Airflow 2.10.4** — оркестрация
- **Docker / Docker Compose**
- **PostgreSQL 16** — метабаза Airflow
- **SQLite** — хранилище результатов ETL

## Архитектура

1. **Extract** — запрос к `api.exchangerate-api.com` за курсом USD/RUB.
2. **Transform** — извлечение курса и форматирование метки времени.
3. **Load** — сохранение пары `(timestamp, rate)` в таблицу `usd_rates` (SQLite).

DAG: `dags/my_first_dag.py` → `currency_etl`.

## Запуск

### 1. Docker Desktop
Установи и запусти [Docker Desktop](https://www.docker.com/products/docker-desktop/).

### 2. Клонировать и настроить окружение
```bash
git clone https://github.com/SOF1A1/airflow-etl-project.git
cd airflow-etl-project
cp .env.example .env    # Windows PowerShell: Copy-Item .env.example .env
```
Открой `.env` и задай свои пароли (`POSTGRES_PASSWORD`, `AIRFLOW_ADMIN_PASSWORD`).

### 3. Запустить
```bash
docker compose up -d
```
Первый запуск долгий — Airflow инициализируется пару минут.

### 4. Открыть Airflow
http://localhost:8080 — логин и пароль возьми из `.env` (`AIRFLOW_ADMIN_USER` / `AIRFLOW_ADMIN_PASSWORD`).

### 5. Запустить DAG
Найди `currency_etl` → включи тумблер → **Trigger DAG**. Через 20–30 секунд появится зелёный статус.

### 6. Проверить данные
```bash
docker compose exec airflow sqlite3 /opt/airflow/data/currency.db "SELECT * FROM usd_rates;"
```

Данные лежат в `./data/currency.db` на хосте (volume), поэтому не теряются при перезапуске контейнеров.

## Структура

```
.
├── dags/
│   └── my_first_dag.py      # DAG currency_etl
├── data/                    # SQLite (volume, не в git)
├── docker-compose.yaml
├── requirements.txt
├── .env.example
└── README.md
```
