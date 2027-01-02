from functools import lru_cache

from src.config import LEICESTER_ID, SHOT_WINDOW
from src.database import connect, run_measure


@lru_cache
def get_connection():
    return connect()


@lru_cache(maxsize=512)
def cached_measure(name, parameters):
    return run_measure(get_connection(), name, dict(parameters))


def load(name, **parameters):
    return cached_measure(name, tuple(parameters.items())).copy()


def leicester_rows(name, scope="all"):
    frame = load(name)
    return frame[(frame["team_id"] == LEICESTER_ID) & (frame["scope"] == scope)]


def leicester_row(name, scope="all"):
    return leicester_rows(name, scope).iloc[0]


def season_values(name):
    frame = load(name)
    return frame[frame["scope"] == "all"]


def season_correlation(first, second):
    values = [season_values(name).set_index("team_id")["value"] for name in (first, second)]
    return values[0].corr(values[1])


def shot_row(scope="all", window=SHOT_WINDOW):
    rows = leicester_rows("shot_after_recovery", scope)
    return rows[(rows["window_seconds"] == window) & (rows["definition"] == "full")].iloc[0]
