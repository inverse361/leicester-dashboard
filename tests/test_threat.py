import pandas as pd
import pytest

from src.config import LEICESTER_ID, MIN_MINUTES, XT_COLUMNS, XT_ROWS, XT_TOLERANCE
from src.database import run_measure
from src.pitch import xt_zone_map
from src.screens.players import leicester_players, xt_players_chart
from src.threat import zone_values

CONTROL_VALUES = [("Riyad Mahrez", 0.25, 7, 63), ("Jamie Vardy", 0.15, 1, 36), ("N'Golo Kanté", 0.09, 27, 69)]


@pytest.fixture(scope="module")
def zones(connection):
    return run_measure(connection, "xt_zone_values")


@pytest.fixture(scope="module")
def players(connection):
    frame = run_measure(connection, "player_measures")
    return frame[frame["measure"] == "xt"]


def test_two_zones_calculated_by_hand():
    zones = pd.DataFrame(
        {"zone": [0, 1], "zone_column": [0, 1], "zone_row": [0, 0], "shot_probability": [0, 0.2], "xg_per_shot": [0, 0.5]}
    )
    transitions = pd.DataFrame({"start_zone": [0], "end_zone": [1], "probability": [0.5]})
    assert zone_values(zones, transitions)["value"].tolist() == pytest.approx([0.05, 0.1])


def test_every_zone_has_a_value(zones):
    assert len(zones) == XT_COLUMNS * XT_ROWS
    assert zones["value"].between(0, 1, inclusive="neither").all()


def test_values_do_not_change_after_another_step(connection):
    difference = connection.execute(
        """
        WITH next_step AS (
            SELECT xt_zones.zone, ANY_VALUE(shot_probability * xg_per_shot) + SUM(probability * reached.value) AS value
            FROM xt_zones
            JOIN xt_transitions ON xt_transitions.start_zone = xt_zones.zone
            JOIN xt_values AS reached ON reached.zone = xt_transitions.end_zone
            GROUP BY xt_zones.zone
        )
        SELECT MAX(ABS(next_step.value - xt_values.value)), COUNT(*) FROM next_step JOIN xt_values USING (zone)
        """
    ).fetchone()
    assert difference[0] < XT_TOLERANCE
    assert difference[1] == XT_COLUMNS * XT_ROWS


def test_zone_in_front_of_goal_is_worth_more_than_own_half(zones):
    central = zones["zone_row"].isin([XT_ROWS // 2 - 1, XT_ROWS // 2])
    in_front = zones[central & (zones["zone_column"] == XT_COLUMNS - 1)]
    own_half = zones[zones["zone_column"] < XT_COLUMNS // 2]
    assert in_front["value"].min() > 10 * own_half["value"].max()


def test_set_pieces_are_not_moves(connection):
    kinds = connection.execute(
        "SELECT DISTINCT sub_type FROM xt_moves JOIN events USING (match_id, event_index) WHERE sub_type IS NOT NULL"
    ).fetchall()
    assert {kind for kind, in kinds} == {"Recovery", "Interception"}


@pytest.mark.parametrize("name, value, rank, peers", CONTROL_VALUES)
def test_control_values(players, name, value, rank, peers):
    row = players[players["player_name"] == name].iloc[0]
    assert row["value"] == pytest.approx(value, abs=0.005)
    assert (row["league_rank"], row["peers"]) == (rank, peers)


def test_deulofeu_and_ozil_are_among_the_best(players):
    best = players[players["has_enough_minutes"]].nlargest(5, "value")["player_name"].tolist()
    assert {"Gerard Deulofeu", "Mesut Özil"} <= set(best)


def test_map_has_a_stronger_colour_for_a_higher_value(zones):
    ordered = zones.sort_values("value")
    shapes = [shape for shape in xt_zone_map(ordered).layout.shapes if shape.fillcolor]
    opacities = [shape.opacity for shape in shapes]
    assert len(opacities) == XT_COLUMNS * XT_ROWS
    assert opacities == sorted(opacities)


def test_chart_shows_leicester_players_with_enough_minutes(players):
    expected = players[(players["team_id"] == LEICESTER_ID) & (players["minutes"] >= MIN_MINUTES)]
    bars = xt_players_chart(leicester_players())["figure"].data[0]
    assert set(bars.y) == set(expected["player_name"])
    assert list(bars.x) == sorted(bars.x)
