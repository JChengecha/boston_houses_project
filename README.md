# Boston Housing Data Pipeline

A local ELT pipeline built from scratch using Python, DuckDB, and Parquet — demonstrating core data engineering principles: layered architecture, type enforcement, automated quality checks, and a single-command entry point.

---

## Project Overview

This pipeline ingests the Boston Housing dataset from Kaggle, moves it through a structured three-layer architecture, applies transformations and type enforcement, and validates the output with automated data quality checks — all orchestrated from a single entry point.

**Dataset:** [Boston House Price Data](https://www.kaggle.com/datasets/arunjathari/bostonhousepricedata) — 506 rows, 14 features  
**Stack:** Python · DuckDB · Pandas · Parquet · Kaggle API

---

## Architecture

```
Kaggle API
    │
    ▼
data/raw/          ← Raw CSV, never modified (source of truth)
    │
    ▼
data/staging/      ← Parquet format (typed, compressed, columnar)
    │
    ▼
warehouse/         ← DuckDB (raw_boston → boston_housing_clean)
```

Each layer is intentional:
- **Raw** preserves the original source exactly as received
- **Staging** converts to Parquet for efficient downstream processing
- **Warehouse** holds both the raw table and the clean, transformed table

---

## Pipeline Steps

### 1. Ingestion (`pipeline/ingest.py`)
- Authenticates with Kaggle API and downloads the dataset
- Auto-detects the CSV filename — no hardcoded paths
- Saves raw data to `data/raw/` untouched
- Converts to Parquet and writes to `data/staging/`
- Loads into DuckDB as `raw_boston` table

### 2. Transformation (`pipeline/transform.py`)
- Reads from `raw_boston` in the warehouse
- Renames cryptic column names to readable equivalents (e.g. `CRIM` → `crime_rate`)
- Enforces data types (`CHAS` → bool, `RAD` → int)
- Derives a `price_band` feature using value bins (Low / Medium / High / Premium)
- Writes output to `boston_housing_clean` table

### 3. Quality Checks (`pipeline/quality.py`)
- **Null check** — fails if critical columns (`crime_rate`, `avg_rooms`, `median_house_value`) contain nulls
- **Range check** — validates values fall within expected bounds per column
- **Row count check** — confirms no rows lost or gained between layers
- Raises a hard error and halts the pipeline if any check fails

---

## Quickstart

### Prerequisites
- Python 3.10+
- Kaggle API credentials (`.env` file with `KAGGLE_USERNAME` and `KAGGLE_KEY`)

### Setup

```bash
git clone <repo-url>
cd boston_houses_project

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
```

### Run the full pipeline

```bash
python run_pipeline.py
```

Expected output:
```
BOSTON HOUSING DATA ETL PIPELINE
>>> Ingestion Step       ✓ 506 rows loaded
>>> Transformation Step  ✓ columns renamed, price_band derived
>>> Quality Checks Step  ✓ all checks passed
PIPELINE COMPLETE
```

---

## Project Structure

```
boston_houses_project/
├── data/
│   ├── raw/                  ← downloaded CSV (gitignored)
│   └── staging/              ← parquet intermediate (gitignored)
├── pipeline/
│   ├── ingest.py
│   ├── transform.py
│   └── quality.py
├── warehouse/                ← DuckDB file (gitignored)
├── exploration/              ← SQL queries for ad-hoc analysis
├── run_pipeline.py           ← single entry point
├── requirements.txt
└── README.md
```

---

## Key Design Decisions

**Why DuckDB?**  
Serverless, embeddable, and SQL-native. No infrastructure to manage locally while still mirroring how columnar warehouses (Snowflake, BigQuery) behave. Production-relevant without the cloud bill.

**Why Parquet for staging?**  
Columnar format means faster reads on analytical queries, built-in type enforcement, and significantly smaller file sizes versus CSV. Industry standard for data lake staging layers.

**Why separate quality checks?**  
Quality gates that live outside transformation logic are easier to extend, test, and reuse. A pipeline that fails loudly on bad data is safer than one that silently passes it downstream.

---

## What's Next

This project is Part 1 of a 5-project data engineering portfolio:

| # | Project | Focus |
|---|---------|-------|
| 1 | Boston Housing *(this)* | Local ELT, DuckDB, data quality |
| 2 | TBD | SQL modeling, dbt |
| 3 | TBD | Orchestration with Airflow/Prefect |
| 4 | TBD | Cloud storage and pipelines |
| 5 | TBD | Streaming or AI-ready data layer |

---

## Author

Built by **Kirika** as part of a project-based data engineering learning path.  
Nairobi, Kenya · 2026