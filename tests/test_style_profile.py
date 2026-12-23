import pytest

from src.config import LEICESTER_ID
from src.database import run_measure
from src.screens.style import profile_measures, style_profile

CONTROL_VALUES = [
    ("pass_share", 42.6, 50.0, 18, 0.05),
    ("pass_accuracy", 68.9, 76.0, 18, 0.05),
    ("long_passes", 19.8, 16.3, 4, 0.05),
    ("forward_play", 0.50, 0.45, 1, 0.005),
    ("shot_quality", 0.111, 0.093, 1, 0.0005),
    ("recoveries_per_match", 87.0, 80.5, 1, 0.05),
]


def whole_season(connection, name):
    frame = run_measure(connection, name)
    return frame[frame["scope"] == "all"]


@pytest.mark.parametrize("name, value, average, rank, tolerance", CONTROL_VALUES)
def test_control_values(connection, name, value, average, rank, tolerance):
    frame = whole_season(connection, name)
    row = frame[frame["team_id"] == LEICESTER_ID].iloc[0]
    assert row["value"] == pytest.approx(value, abs=tolerance)
    assert row["league_average"] == pytest.approx(average, abs=tolerance)
    assert row["league_rank"] == rank


@pytest.mark.parametrize("name", [name for name, *_ in CONTROL_VALUES])
def test_every_measure_has_twenty_teams(connection, name):
    frame = whole_season(connection, name)
    assert len(frame) == frame["team_id"].nunique() == 20


def test_first_place_in_shot_quality_is_not_a_clear_lead(connection):
    first, second = whole_season(connection, "shot_quality").nlargest(2, "value").itertuples()
    assert (first.team_id, second.team) == (LEICESTER_ID, "Arsenal")
    assert first.value / second.value < 1.01


def test_section_shows_all_measures_with_all_teams():
    assert [name for name, *_ in profile_measures()] == [name for name, *_ in CONTROL_VALUES]
    rows = next(block["text"] for block in style_profile() if block["kind"] == "html")
    assert rows.count("class='row profile'") == len(CONTROL_VALUES)
    assert rows.count("class='own'") == len(CONTROL_VALUES)
    assert rows.count("class=''") == 19 * len(CONTROL_VALUES)
