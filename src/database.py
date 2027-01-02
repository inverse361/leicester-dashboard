import duckdb
import pandas as pd

from src import config
from src.threat import zone_values

PARQUET_TABLES = ["matches", "players", "stints", "events"]
BASE_TABLES = [
    "team_matches", "match_scopes", "ball_spells", "recoveries", "shots", "player_minutes", "goalkeepers",
    "forward_moves", "receipts",
]
XT_TABLES = ["xt_moves", "xt_zones", "xt_transitions"]


def read_sql(name):
    return (config.SQL_DIR / f"{name}.sql").read_text(encoding="utf-8")


def settings_frame():
    return pd.DataFrame(
        [
            {
                "shot_window": config.SHOT_WINDOW,
                "box_x": config.BOX_X,
                "box_y_min": config.BOX_Y_MIN,
                "box_y_max": config.BOX_Y_MAX,
                "ppda_pass_max_x": config.PPDA_PASS_MAX_X,
                "pitch_length": config.PITCH_LENGTH,
                "pitch_width": config.PITCH_WIDTH,
                "pitch_length_meters": config.PITCH_LENGTH_METERS,
                "zone_columns": config.ZONE_COLUMNS,
                "zone_rows": config.ZONE_ROWS,
                "min_minutes": config.MIN_MINUTES,
                "min_pressed_receipts": config.MIN_PRESSED_RECEIPTS,
                "xt_columns": config.XT_COLUMNS,
                "xt_rows": config.XT_ROWS,
            }
        ]
    )


def save_frame(connection, name, frame):
    connection.register("frame_to_save", frame)
    connection.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM frame_to_save")
    connection.unregister("frame_to_save")


def save_zone_values(connection):
    for table in XT_TABLES:
        connection.execute(read_sql(table))
    zones, transitions = connection.table("xt_zones").df(), connection.table("xt_transitions").df()
    save_frame(connection, "xt_values", zone_values(zones, transitions))


def connect():
    connection = duckdb.connect()
    for table in PARQUET_TABLES:
        path = (config.PARQUET_DIR / f"{table}.parquet").as_posix()
        connection.execute(f"CREATE VIEW {table} AS SELECT * FROM read_parquet('{path}')")
    save_frame(connection, "settings", settings_frame())
    save_frame(connection, "shot_windows", pd.DataFrame({"window_seconds": config.SHOT_WINDOWS}))
    for table in BASE_TABLES:
        connection.execute(read_sql(table))
    save_zone_values(connection)
    return connection


def run_measure(connection, name, parameters=None):
    return connection.cursor().execute(read_sql(name), parameters or {}).df()
