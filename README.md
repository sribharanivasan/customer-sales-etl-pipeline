# Customer Sales ETL Pipeline

A beginner-friendly batch ETL project that ingests raw customer orders from CSV, validates and transforms the records, and loads clean data into SQLite for analysis.

## Architecture

`data/raw/sales.csv` → Extract → Validate & Transform → Load → SQLite

## What it demonstrates

- Python ETL design with separate extract, transform, and load stages
- Data quality checks for missing values, invalid quantities, prices, and duplicate order IDs
- Reproducible local analytics using SQLite
- Logging and automated tests

## Project structure

```
customer-sales-etl-pipeline/
├── data/raw/sales.csv
├── output/                 # generated database and rejected rows
├── sql/analytics.sql
├── src/etl.py
├── tests/test_etl.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10+
- No third-party packages required

## Run

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1

python src/etl.py
```

The pipeline creates `output/sales.db` and `output/rejected_rows.csv`. It can be run repeatedly; the target table is rebuilt from the current input file.

## Validate

```bash
python -m unittest discover -s tests -v
```

## Example SQL

Open `output/sales.db` with SQLite and run:

```sql
SELECT product, SUM(quantity * unit_price) AS revenue
FROM sales
GROUP BY product
ORDER BY revenue DESC;
```

More examples are in [sql/analytics.sql](sql/analytics.sql).

## Data

The included CSV is fictional sample data created for learning. It contains no real customer information.

## Possible extensions

- Replace CSV input with PostgreSQL or a REST API
- Add a scheduled run with Apache Airflow
- Add incremental loading and a warehouse such as Snowflake
- Publish data-quality metrics to a dashboard
