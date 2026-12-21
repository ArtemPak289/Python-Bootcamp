#!/usr/bin/env python3
"""
ETL script for collecting weather data from the Open-Meteo API.

Scheduled Execution (cron example):
*/3 * * * * /usr/bin/python3 /path/to/Project05-Pangolin-Weather-DWH/ex01/etl.py >> /var/log/weather_etl.log 2>&1
"""

from __future__ import annotations

import datetime
import os
import time
import requests

try:
    import psycopg2
    USE_PSYCOPG2 = True
except ImportError:
    import pg8000.native
    USE_PSYCOPG2 = False

DB_NAME = os.getenv("PGDATABASE", "pangolin_db")
DB_USER = os.getenv("PGUSER", "postgres")
DB_HOST = os.getenv("PGHOST", "localhost")
DB_PORT = int(os.getenv("PGPORT", "5432"))
DB_PASS = os.getenv("PGPASSWORD", None)

PARAM_MAPPING = {
    "temperature_2m": "Temperature (2 m)",
    "relative_humidity_2m": "Relative Humidity (2 m)",
    "rain": "Rain",
    "wind_speed_10m": "Wind Speed (10 m)",
    "wind_direction_10m": "Wind Direction (10 m)",
}

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

UPSERT_SQL_PSYCOPG2 = """
    INSERT INTO weather_attribute (ts_date, city_id, attribute_id, value)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT (city_id, attribute_id, ts_date) DO UPDATE
    SET value = EXCLUDED.value;
"""

UPSERT_SQL_PG8000 = """
    INSERT INTO weather_attribute (ts_date, city_id, attribute_id, value)
    VALUES (:ts, :c, :a, :v)
    ON CONFLICT (city_id, attribute_id, ts_date) DO UPDATE
    SET value = EXCLUDED.value;
"""


def get_db_connection():
    if USE_PSYCOPG2:
        return psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            host=DB_HOST,
            port=DB_PORT,
            password=DB_PASS,
        )
    return pg8000.native.Connection(
        user=DB_USER,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        password=DB_PASS,
    )


def ensure_current_partition(conn) -> None:
    query = "SELECT create_weather_partition(CURRENT_DATE::timestamptz);"
    if USE_PSYCOPG2:
        with conn.cursor() as cur:
            cur.execute(query)
        conn.commit()
    else:
        conn.run(query)


def fetch_cities(conn):
    query = "SELECT id, name, latitude, longitude FROM city ORDER BY id;"
    if USE_PSYCOPG2:
        with conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()
    return conn.run(query)


def fetch_attributes(conn) -> dict[str, int]:
    query = "SELECT id, name FROM attribute;"
    if USE_PSYCOPG2:
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
    else:
        rows = conn.run(query)
    return {row[1]: row[0] for row in rows}


def fetch_weather(lat: float, lon: float) -> dict:
    params = {
        "latitude": float(lat),
        "longitude": float(lon),
        "current": "temperature_2m,relative_humidity_2m,rain,wind_speed_10m,wind_direction_10m",
    }
    resp = requests.get(OPEN_METEO_URL, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json().get("current", {})


def build_records(current_data: dict, city_id: int, attr_map: dict[str, int], ts: datetime.datetime) -> list[tuple]:
    """Convert Open-Meteo current payload into DB upsert tuples, skipping None values."""
    records: list[tuple] = []
    for api_key, attr_name in PARAM_MAPPING.items():
        if api_key in current_data and attr_name in attr_map:
            val = current_data[api_key]
            if val is None:
                continue
            attr_id = attr_map[attr_name]
            records.append((ts, city_id, attr_id, float(val)))
    return records


def run_etl() -> int:
    print(f"[{datetime.datetime.now(datetime.timezone.utc).isoformat()}] Starting ETL run...")
    conn = get_db_connection()
    try:
        ensure_current_partition(conn)
        cities = fetch_cities(conn)
        attr_map = fetch_attributes(conn)

        print(f"Loaded {len(cities)} cities and {len(attr_map)} attributes from database.")

        records_to_insert: list[tuple] = []
        now_ts = datetime.datetime.now(datetime.timezone.utc)

        for city_id, city_name, lat, lon in cities:
            try:
                current_data = fetch_weather(lat, lon)
                records_to_insert.extend(build_records(current_data, city_id, attr_map, now_ts))
                time.sleep(0.1)
            except Exception as exc:
                print(f"Warning: Failed to fetch weather for {city_name} (ID {city_id}): {exc}")

        if USE_PSYCOPG2:
            with conn.cursor() as cur:
                from psycopg2.extras import execute_batch
                execute_batch(cur, UPSERT_SQL_PSYCOPG2, records_to_insert)
            conn.commit()
        else:
            for rec in records_to_insert:
                conn.run(
                    UPSERT_SQL_PG8000,
                    ts=rec[0],
                    c=rec[1],
                    a=rec[2],
                    v=rec[3],
                )

        print(
            f"[{datetime.datetime.now(datetime.timezone.utc).isoformat()}] "
            f"Successfully loaded {len(records_to_insert)} weather records."
        )
        return len(records_to_insert)
    finally:
        conn.close()


if __name__ == "__main__":
    run_etl()
