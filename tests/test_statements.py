from src.config import LEICESTER_ID
from src.database import run_measure


def leicester(connection, name, **conditions):
    frame = run_measure(connection, name)
    frame = frame[(frame["team_id"] == LEICESTER_ID) & (frame["scope"] == conditions.pop("scope", "all"))]
    for column, value in conditions.items():
        frame = frame[frame[column] == value]
    return frame.iloc[0]


def test_recovery_statement_holds_for_every_window_and_definition(connection):
    for window in (10, 15, 20):
        for definition in ("full", "without first-touch passes"):
            row = leicester(connection, "shot_after_recovery", window_seconds=window, definition=definition)
            assert row["league_rank"] <= 3


def test_goals_after_recovery_statement(connection):
    row = leicester(connection, "goals_after_recovery")
    assert (row["value"], row["all_goals"], row["league_rank"]) == (30, 68, 1)


def test_deep_recovery_statement_holds_for_every_window(connection):
    frame = run_measure(connection, "deep_danger_windows")
    rows = frame[frame["team_id"] == LEICESTER_ID]
    assert len(rows) == 3
    assert (rows["value"] > rows["league_average"]).all()
    assert (rows["league_rank"] <= 5).all()


def test_counters_and_pressing_statement(connection):
    counters, ppda = leicester(connection, "counter_attacks"), leicester(connection, "ppda")
    assert counters["counters_rank"] == 1
    assert ppda["value"] > ppda["league_average"]
    assert ppda["league_rank"] > 10


def test_weakness_statements(connection):
    crosses = leicester(connection, "conceded_profile", measure="Accurate crosses by opponents")
    headers = leicester(connection, "conceded_profile", measure="Opponent xG from headers")
    corners = leicester(connection, "conceded_profile", scope="home", measure="Opponent xG from corners")
    assert max(crosses["league_rank"], headers["league_rank"], corners["league_rank"]) <= 3
    assert leicester(connection, "ppda", scope="home")["league_rank"] >= 15


def test_high_press_against_leicester_statement(connection):
    row = leicester(connection, "recoveries_by_third", side="opponent recoveries", third="attacking third")
    assert row["value"] < row["league_average"]
    assert row["league_rank"] >= 15
