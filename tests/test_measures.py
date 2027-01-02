import pytest

from src.config import LEICESTER_ID, MIN_MINUTES, ZONE_COLUMNS, ZONE_ROWS
from src.database import run_measure

RANKED_MEASURES = [
    "time_to_shot",
    "danger_after_recovery",
    "counter_attacks",
    "ppda",
    "possession",
    "goals_after_recovery",
    "forward_speed",
    "time_on_ball",
    "ball_retention",
]
CHECKED_SEQUENCES = [(136, 11.9), (261, 8.9)]


@pytest.mark.parametrize("name", RANKED_MEASURES)
def test_measure_has_twenty_ranked_teams_in_each_scope(connection, name):
    frame = run_measure(connection, name)
    for _, group in frame.groupby("scope"):
        assert len(group) == 20
        assert group["league_rank"].between(1, 20).all()
        assert group["value"].mean() == pytest.approx(group["league_average"].iloc[0])


def test_recoveries_home_and_away_sum_to_all(connection):
    frame = run_measure(connection, "danger_after_recovery")
    totals = frame[frame["team_id"] == LEICESTER_ID].set_index("scope")["recoveries"]
    assert totals["home"] + totals["away"] == totals["all"]


def test_goal_sources_sum_to_season_goals(connection):
    frame = run_measure(connection, "goal_sources")
    leicester = frame[(frame["team_id"] == LEICESTER_ID) & (frame["scope"] == "all")]
    goals = leicester.groupby("side")["goals"].sum()
    assert goals["scored"] == 68
    assert goals["conceded"] == 36


def test_every_entry_zone_has_twenty_teams_in_each_scope(connection):
    frame = run_measure(connection, "conceded_entries")
    teams = frame.groupby(["scope", "zone_column", "zone_row"])["team_id"].agg(["size", "nunique"])
    assert len(teams) == 3 * ZONE_COLUMNS * ZONE_ROWS
    assert (teams == 20).all(axis=None)


def test_xg_without_penalties(connection):
    season = run_measure(connection, "season_summary")
    leicester = season[season["team_id"] == LEICESTER_ID].set_index("scope")
    xg = leicester["xg_without_penalties"]
    assert xg["all"] == pytest.approx(56.1, abs=0.05)
    assert xg["home"] + xg["away"] == pytest.approx(xg["all"])
    assert leicester["xg_without_penalties_rank"].to_dict() == {"all": 5, "away": 1, "home": 7}


def test_possession_is_the_share_of_passes(connection):
    frame = run_measure(connection, "possession")
    season = frame[frame["scope"] == "all"]
    leicester = season[season["team_id"] == LEICESTER_ID].iloc[0]
    assert leicester["value"] == pytest.approx(100 * 15093 / 35551)
    assert leicester["league_rank"] == 18
    all_passes = connection.execute("SELECT COUNT(*) FROM events WHERE event_type = 'Pass'").fetchone()[0]
    assert season["passes"].sum() == all_passes


def test_match_summary_adds_up_to_season(connection):
    matches = run_measure(connection, "match_summary")
    season = run_measure(connection, "season_summary")
    match_xg = matches.loc[matches["team_id"] == LEICESTER_ID, "xg"].sum()
    is_leicester_season = (season["team_id"] == LEICESTER_ID) & (season["scope"] == "all")
    assert match_xg == pytest.approx(season.loc[is_leicester_season, "xg_for"].iloc[0])


def test_percentiles_only_for_players_with_enough_minutes(connection):
    frame = run_measure(connection, "player_measures")
    with_percentile = frame[frame["percentile"].notna()]
    assert with_percentile["minutes"].min() >= MIN_MINUTES
    assert with_percentile["percentile"].between(0, 100).all()
    assert frame.loc[frame["minutes"] < MIN_MINUTES, "percentile"].isna().all()


def test_player_rank_matches_percentile(connection):
    frame = run_measure(connection, "player_measures")
    frame = frame[frame["percentile"].notna()]
    assert (frame.loc[frame["percentile"] == 100, "league_rank"] == 1).all()
    assert (frame["league_rank"] <= frame["peers"]).all()
    kante = frame[(frame["player_name"] == "N'Golo Kanté") & (frame["measure"] == "recoveries")].iloc[0]
    assert (kante["league_rank"], kante["peers"]) == (2, 69)


@pytest.mark.parametrize("spell_id, seconds", CHECKED_SEQUENCES)
def test_sequences_checked_by_hand(connection, spell_id, seconds):
    row = connection.execute(
        "SELECT seconds_to_shot, shot_in_window FROM recoveries WHERE match_id = 3754290 AND spell_id = ?",
        [spell_id],
    ).fetchone()
    assert round(row[0], 1) == seconds
    assert row[1]


def test_interception_by_simpson_checked_by_hand(connection):
    row = connection.execute(
        """
        SELECT recovery_kind, ROUND(seconds_to_shot, 1), shot_in_window
        FROM recoveries
        WHERE match_id = 3754290 AND event_index = 2987
        """
    ).fetchone()
    assert row == ("interception", 14.2, True)


def test_minutes_do_not_depend_on_summing_order(connection):
    minutes = run_measure(connection, "player_measures")["minutes"]
    assert (minutes == minutes.round(6)).all()
