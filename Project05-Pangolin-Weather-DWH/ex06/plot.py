#!/usr/bin/env python3
"""
Exercise 06: Data Product - Time-Series Weather Dashboard
Tech Stack: Python + pg8000/psycopg2 + pandas + seaborn + matplotlib (Agg)

Connects to the database, extracts time-series metrics from ANSI-SPARC views,
and generates a multi-panel visual dashboard saved to screenshot.png.
"""

from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")  # Must be configured before importing pyplot
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

try:
    import pg8000.native
    USE_PG8000 = True
except ImportError:
    import psycopg2
    USE_PG8000 = False

DB_NAME = os.getenv("PGDATABASE", "pangolin_db")
DB_USER = os.getenv("PGUSER", "postgres")
DB_HOST = os.getenv("PGHOST", "localhost")
DB_PORT = int(os.getenv("PGPORT", "5432"))
DB_PASS = os.getenv("PGPASSWORD", None)

METRIC_VIEWS = [
    {
        "view": "v_temperature_2m",
        "col": "Temperature (2 m)",
        "title": "Температура воздуха на высоте 2 м (°C)",
        "unit": "°C",
        "palette": "coolwarm",
    },
    {
        "view": "v_relative_humidity_2m",
        "col": "Relative Humidity (2 m)",
        "title": "Относительная влажность воздуха (%)",
        "unit": "%",
        "palette": "Blues",
    },
    {
        "view": "v_rain",
        "col": "Rain",
        "title": "Количество осадков (мм)",
        "unit": "мм",
        "palette": "mako",
    },
    {
        "view": "v_wind_speed_10m",
        "col": "Wind Speed (10 m)",
        "title": "Скорость ветра на высоте 10 м (км/ч)",
        "unit": "км/ч",
        "palette": "viridis",
    },
    {
        "view": "v_wind_direction_10m",
        "col": "Wind Direction (10 m)",
        "title": "Направление ветра (градусы)",
        "unit": "°",
        "palette": "twilight",
    },
]


def _quote_ident(identifier: str) -> str:
    """Safely double-quote a PostgreSQL identifier."""
    return '"' + identifier.replace('"', '""') + '"'


def build_view_query(view_name: str, val_col: str) -> str:
    """Build a SELECT query with safely quoted view and column identifiers."""
    return f'SELECT "Город", "Дата", {_quote_ident(val_col)} FROM {_quote_ident(view_name)} ORDER BY "Дата" ASC;'


def load_view_data(view_name: str, val_col: str) -> pd.DataFrame:
    query = build_view_query(view_name, val_col)
    if USE_PG8000:
        conn = pg8000.native.Connection(
            user=DB_USER,
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            password=DB_PASS,
        )
        try:
            rows = conn.run(query)
            df = pd.DataFrame(rows, columns=["Город", "Дата", val_col])
        finally:
            conn.close()
    else:
        import psycopg2
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            host=DB_HOST,
            port=DB_PORT,
            password=DB_PASS,
        )
        try:
            df = pd.read_sql_query(query, conn)
        finally:
            conn.close()

    df["Дата"] = pd.to_datetime(df["Дата"])
    df[val_col] = pd.to_numeric(df[val_col], errors="coerce")
    return df


def generate_dashboard(output_file: str = "ex06/screenshot.png") -> str:
    sns.set_theme(style="whitegrid", font="sans-serif")
    fig, axes = plt.subplots(5, 1, figsize=(18, 24), sharex=False)
    fig.suptitle(
        "Platform V Pangolin: Мониторинг временных рядов погоды по городам России\n"
        "(На основе виртуальных таблиц ANSI-SPARC)",
        fontsize=20,
        fontweight="bold",
        y=0.995,
    )

    for idx, metric_info in enumerate(METRIC_VIEWS):
        ax = axes[idx]
        view_name = metric_info["view"]
        val_col = metric_info["col"]
        title = metric_info["title"]
        unit = metric_info["unit"]

        print(f"Loading data from view: {view_name}...")
        df = load_view_data(view_name, val_col)

        if df.empty:
            ax.text(0.5, 0.5, f"Нет данных для {view_name}", ha="center", va="center", fontsize=14)
            continue

        cities = sorted(df["Город"].unique())
        palette = sns.color_palette("tab20", n_colors=len(cities))

        for c_idx, city_name in enumerate(cities):
            city_df = df[df["Город"] == city_name].sort_values("Дата")
            ax.plot(
                city_df["Дата"],
                city_df[val_col],
                marker="o",
                markersize=4,
                linewidth=1.8,
                label=city_name,
                color=palette[c_idx % len(palette)],
            )

        ax.set_title(title, fontsize=14, fontweight="bold", pad=10)
        ax.set_ylabel(f"{val_col} ({unit})", fontsize=11)
        ax.set_xlabel("Время наблюдения", fontsize=11)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m %H:%M"))
        ax.tick_params(axis="x", rotation=25)
        ax.grid(True, linestyle="--", alpha=0.6)

        ax.legend(
            loc="center left",
            bbox_to_anchor=(1.01, 0.5),
            ncol=2,
            fontsize=8,
            title="Города",
            title_fontsize=9,
            frameon=True,
        )

    plt.tight_layout(rect=[0, 0, 0.88, 0.99])
    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
    plt.savefig(output_file, dpi=160, bbox_inches="tight")
    plt.close()
    print(f"Successfully generated weather dashboard: {output_file}")
    return output_file


if __name__ == "__main__":
    out_path = sys.argv[1] if len(sys.argv) > 1 else "ex06/screenshot.png"
    generate_dashboard(out_path)
