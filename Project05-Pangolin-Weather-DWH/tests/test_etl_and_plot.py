from __future__ import annotations

import datetime
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import matplotlib
import pandas as pd

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "ex01"))
sys.path.insert(0, str(_ROOT / "ex06"))

import etl  # noqa: E402
import plot  # noqa: E402


def test_etl_defaults_and_null_handling():
    assert etl.DB_USER == (etl.os.getenv("PGUSER") or "postgres")

    attr_map = {
        "Temperature (2 m)": 1,
        "Relative Humidity (2 m)": 2,
        "Rain": 3,
        "Wind Speed (10 m)": 4,
        "Wind Direction (10 m)": 5,
    }
    ts = datetime.datetime(2026, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)
    payload = {
        "temperature_2m": 21.5,
        "relative_humidity_2m": None,  # Must be skipped, not crash float(None)
        "rain": 0,
        "wind_speed_10m": 5.2,
        "wind_direction_10m": None,
    }
    records = etl.build_records(payload, city_id=10, attr_map=attr_map, ts=ts)
    assert len(records) == 3
    assert (ts, 10, 1, 21.5) in records
    assert (ts, 10, 3, 0.0) in records
    assert (ts, 10, 4, 5.2) in records


def test_etl_upsert_sql_unified():
    assert "ON CONFLICT (city_id, attribute_id, ts_date) DO UPDATE" in etl.UPSERT_SQL_PSYCOPG2
    assert "ON CONFLICT (city_id, attribute_id, ts_date) DO UPDATE" in etl.UPSERT_SQL_PG8000


def test_etl_run_calls_partition_and_skips_none():
    fake_conn = MagicMock()
    fake_cursor = MagicMock()
    fake_conn.cursor.return_value.__enter__.return_value = fake_cursor

    with (
        patch.object(etl, "USE_PSYCOPG2", True),
        patch.object(etl, "get_db_connection", return_value=fake_conn),
        patch.object(etl, "fetch_cities", return_value=[(1, "Moscow", 55.75, 37.61)]),
        patch.object(etl, "fetch_attributes", return_value={"Temperature (2 m)": 1, "Rain": 3}),
        patch.object(etl, "fetch_weather", return_value={"temperature_2m": 12.3, "rain": None}),
        patch("psycopg2.extras.execute_batch") as mock_batch,
    ):
        count = etl.run_etl()

    assert count == 1
    executed_queries = [call.args[0] for call in fake_cursor.execute.call_args_list]
    assert any("create_weather_partition" in q for q in executed_queries)
    assert mock_batch.called
    batch_rows = mock_batch.call_args.args[2]
    assert len(batch_rows) == 1
    assert batch_rows[0][3] == 12.3


def test_plot_headless_backend_and_query_quoting(tmp_path: Path, monkeypatch):
    assert matplotlib.get_backend().lower() == "agg"
    assert plot.DB_USER == (plot.os.getenv("PGUSER") or "postgres")

    query = plot.build_view_query('v_weird"view', 'Metric "X"')
    assert '"v_weird""view"' in query
    assert '"Metric ""X"""' in query

    sample_df = pd.DataFrame(
        {
            "Город": ["Moscow", "Kazan"],
            "Дата": pd.to_datetime(["2026-01-01 10:00", "2026-01-01 10:05"]),
            "val": [10.0, 12.5],
        }
    )

    def fake_load(_view_name: str, val_col: str) -> pd.DataFrame:
        df = sample_df.copy()
        df = df.rename(columns={"val": val_col})
        return df

    monkeypatch.setattr(plot, "load_view_data", fake_load)

    # Test saving to a bare filename in cwd (previously crashed on os.makedirs(""))
    monkeypatch.chdir(tmp_path)
    out = plot.generate_dashboard("bare_dashboard.png")
    assert out == "bare_dashboard.png"
    out_file = tmp_path / "bare_dashboard.png"
    assert out_file.is_file()
    assert out_file.stat().st_size > 1024
