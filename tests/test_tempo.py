import pytest

from src.config import BLUE, LEICESTER_ID, MIN_MINUTES, MIN_PRESSED_RECEIPTS, ORANGE, ZONE_COLUMNS, ZONE_ROWS
from src.database import run_measure
from src.measures import season_correlation
from src.pitch import speed_zone_map
from src.text import surname

TEAM_VALUES = [
    ("forward_speed", "all", 1.72, 1.51, 1),
    ("forward_speed", "home", 1.63, 1.56, 6),
    ("forward_speed", "away", 1.84, 1.47, 1),
    ("time_on_ball", "all", 0.89, 1.07, 2),
    ("ball_retention", "all", 57.7, 59.7, 15),
]
THIRD_VALUES = [("defensive third", 0.94, 1.19, 1), ("middle third", 0.88, 1.07, 1), ("attacking third", 0.89, 0.98, 4)]
ZONE_VALUES = [(3, 0, 1.90, 1.27, 1), (4, 0, 1.60, 0.93, 1), (2, 1, 1.64, 1.92, 19)]
PLAYER_VALUES = [
    ("Drinkwater", 0.73, 71.1),
    ("Kanté", 1.03, 68.8),
    ("Vardy", 0.12, 56.0),
    ("Mahrez", 1.19, 51.9),
    ("Albrighton", 1.04, 44.8),
]


def leicester(connection, name, scope="all"):
    frame = run_measure(connection, name)
    return frame[(frame["team_id"] == LEICESTER_ID) & (frame["scope"] == scope)]


@pytest.fixture(scope="module")
def players(connection):
    frame = run_measure(connection, "player_tempo")
    return frame[frame["team_id"] == LEICESTER_ID]


@pytest.mark.parametrize("name, scope, value, average, rank", TEAM_VALUES)
def test_team_values(connection, name, scope, value, average, rank):
    row = leicester(connection, name, scope).iloc[0]
    digits = 1 if name == "ball_retention" else 2
    assert (round(row["value"], digits), round(row["league_average"], digits), row["league_rank"]) == (value, average, rank)


def test_speed_with_inaccurate_moves(connection):
    row = leicester(connection, "forward_speed").iloc[0]
    assert (round(row["all_moves_speed"], 2), round(row["all_moves_average"], 2)) == (2.84, 2.42)
    assert row["all_moves_rank"] == 2


def test_ball_kept_without_pressure(connection):
    row = leicester(connection, "ball_retention").iloc[0]
    assert (round(row["unpressed_value"], 1), round(row["unpressed_average"], 1)) == (69.7, 76.1)
    assert row["unpressed_rank"] == 19


@pytest.mark.parametrize("third, value, average, rank", THIRD_VALUES)
def test_time_on_ball_in_each_third(connection, third, value, average, rank):
    row = leicester(connection, "time_on_ball_by_third").set_index("third").loc[third]
    assert (round(row["value"], 2), round(row["league_average"], 2), row["league_rank"]) == (value, average, rank)


def test_every_speed_zone_has_twenty_teams_in_each_scope(connection):
    frame = run_measure(connection, "forward_speed_zones")
    teams = frame.groupby(["scope", "zone_column", "zone_row"])["team_id"].agg(["size", "nunique"])
    assert len(teams) == 3 * ZONE_COLUMNS * ZONE_ROWS
    assert (teams == 20).all(axis=None)


@pytest.mark.parametrize("column, row, value, average, rank", ZONE_VALUES)
def test_speed_zone_values(connection, column, row, value, average, rank):
    zone = leicester(connection, "forward_speed_zones").set_index(["zone_column", "zone_row"]).loc[(column, row)]
    assert (round(zone["value"], 2), round(zone["league_average"], 2), zone["league_rank"]) == (value, average, rank)


def test_speed_zone_colours_show_the_difference_to_the_league(connection):
    zones = leicester(connection, "forward_speed_zones")
    difference = zones["value"] - zones["league_average"]
    shapes = [shape for shape in speed_zone_map(zones).layout.shapes if shape.fillcolor]
    assert [shape.fillcolor for shape in shapes] == [BLUE if value > 0 else ORANGE for value in difference]
    strengths = [opacity for _, opacity in sorted(zip(difference.abs(), (shape.opacity for shape in shapes)))]
    assert strengths == sorted(strengths)


def test_number_of_receipts(connection):
    counts = connection.execute(
        f"""
        SELECT
            COUNT(*),
            COUNT(*) FILTER (WHERE team_id = {LEICESTER_ID}),
            COUNT(*) FILTER (WHERE team_id = {LEICESTER_ID} AND under_pressure)
        FROM receipts
        """
    ).fetchone()
    assert counts == (272_875, 9_929, 1_250)


@pytest.mark.parametrize("table", ["forward_moves", "receipts"])
def test_goalkeepers_are_left_out(connection, table):
    query = f"SELECT COUNT(*) FROM {table} JOIN goalkeepers USING (match_id, player_id)"
    assert connection.execute(query).fetchone() == (0,)


def test_time_is_never_negative(connection):
    assert connection.execute("SELECT MIN(seconds) >= 0 FROM receipts").fetchone() == (True,)
    assert connection.execute("SELECT MIN(seconds) > 0 FROM forward_moves").fetchone() == (True,)


def test_ten_players_meet_both_limits(players):
    assert len(players) == 10
    assert players["minutes"].min() >= MIN_MINUTES
    assert players["pressed_receipts"].min() >= MIN_PRESSED_RECEIPTS


@pytest.mark.parametrize("name, seconds, kept", PLAYER_VALUES)
def test_player_values(players, name, seconds, kept):
    row = players[players["player_name"].map(surname) == name].iloc[0]
    assert (round(row["seconds_on_ball"], 2), round(row["kept_under_pressure"], 1)) == (seconds, kept)


def test_teams_with_less_possession_are_faster():
    assert season_correlation("forward_speed", "possession") == pytest.approx(-0.54, abs=0.005)
