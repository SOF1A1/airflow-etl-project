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

Контейнеры:

| Сервис | Что делает |
|---|---|
| `postgres` | база данных Airflow (метаданные DAG'ов, история запусков) |
| `airflow-init` | один раз при старте: создаёт таблицы и админа из `.env` |
| `airflow-webserver` | веб-интерфейс на `localhost:8080` |
| `airflow-scheduler` | запускает DAG'и по расписанию |

## Запуск

### 1. Docker Desktop

Установи и запусти [Docker Desktop](https://www.docker.com/products/docker-desktop/).

### 2. Клонировать и настроить окружение

```bash
git clone https://github.com/SOF1A1/airflow-etl-project.git
cd airflow-etl-project
cp .env.example .env
```

Windows PowerShell: `Copy-Item .env.example .env`.

Открой `.env` и задай свои пароли (`POSTGRES_PASSWORD`, `AIRFLOW_ADMIN_PASSWORD`).

### 3. Запустить

```bash
docker compose up -d
```

Первый запуск долгий — Airflow инициализируется пару минут.

### 4. Открыть Airflow

http://localhost:8080

Логин: `AIRFLOW_ADMIN_USER`, пароль: `AIRFLOW_ADMIN_PASSWORD` из `.env`.

### 5. Включить DAG

Найди `currency_etl` → включи тумблер (Unpause). Дальше он сам запускается каждые 3 минуты.
Кнопка **Trigger DAG** запускает немедленно.

### 6. Проверить данные

```bash
docker compose exec airflow-scheduler python -c "import sqlite3; print(sqlite3.connect('/opt/airflow/data/currency.db').execute('select * from usd_rates').fetchall())"
```

Или просто открой `./data/currency.db` любым SQLite-клиентом — файл лежит на хосте (volume), поэтому данные не теряются при перезапуске контейнеров.

## Полезное

- Остановить: `docker compose down`
- Остановить и удалить базу Airflow: `docker compose down -v`
- Логи: `docker compose logs -f airflow-scheduler`
- **Если поменял `POSTGRES_PASSWORD` в `.env`** после первого запуска — старый пароль остался в томе Postgres, поэтому нужно `docker compose down -v` и поднять заново.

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
