# Project 05 — Pangolin Weather DWH (PostgreSQL + ETL + Analytics)

An end-to-end **PostgreSQL data warehousing & weather monitoring pipeline** implementing partitioned EAV storage, automated retention policies, ANSI-SPARC external-level views, B-Tree optimization, JSONB audit triggers, Open-Meteo ETL ingestion, and multi-panel time-series visualization — developed as part of the **School 21** software engineering curriculum.

## Pipeline Architecture

| Stage | File(s) | Description |
|-------|---------|-------------|
| **ex00** | `ex00/ddl.sql`, `ex00/dml.sql` | Master dimension tables (`city`, `attraction`) and seed data |
| **ex01** | `ex01/ddl.sql`, `ex01/dml.sql`, `ex01/etl.py` | Partitioned EAV fact table (`weather_attribute`) with dynamic daily partitions + Open-Meteo ETL |
| **ex02** | `ex02/ddl.sql` | 30-minute retention migration to partitioned `weather_attribute_history` with proactive UTC partitions |
| **ex03** | `ex03/ddl.sql` | Dynamic ANSI-SPARC views (`v_temperature_2m`, etc.) with safe slug fallback and auto-creation trigger |
| **ex04** | `ex04/ddl.sql` | Targeted B-Tree indexes without duplicating `UNIQUE`-backed indexes |
| **ex05** | `ex05/ddl.sql` | Audit logging trigger recording JSONB diffs (excluding `coat_of_arms` bytea payload) |
| **ex06** | `ex06/plot.py`, `ex06/screenshot.png` | Headless (`Agg`) multi-panel dashboard using `pandas`, `seaborn`, and `matplotlib` |

## Generated Dashboard Preview

![Weather Dashboard](ex06/screenshot.png)

## Quickstart & Tests

```bash
# Start PostgreSQL 16
docker compose up -d

# Install Python dependencies
pip install -r requirements.txt

# Run unit tests (mocked HTTP/DB + headless rendering)
pytest -q
```
