from src.config import EXPECTED_MATCHES, LEICESTER_ID


def one_row(connection, query):
    return connection.execute(query).fetchone()


def test_league_has_all_matches(connection):
    assert one_row(connection, "SELECT COUNT(*) FROM matches") == (EXPECTED_MATCHES,)
    assert one_row(connection, "SELECT COUNT(DISTINCT match_id) FROM events") == (EXPECTED_MATCHES,)


def test_leicester_season_record(connection):
    record = one_row(
        connection,
        f"""
        SELECT
            COUNT(*),
            COUNT(*) FILTER (WHERE points = 3),
            COUNT(*) FILTER (WHERE points = 1),
            COUNT(*) FILTER (WHERE points = 0),
            SUM(points), SUM(goals_for), SUM(goals_against)
        FROM team_matches
        WHERE team_id = {LEICESTER_ID}
        """,
    )
    assert record == (38, 23, 12, 3, 81, 68, 36)


def test_manchester_city_match_score(connection):
    query = "SELECT home_team, home_score, away_score, away_team FROM matches WHERE match_id = 3754290"
    assert one_row(connection, query) == ("Manchester City", 1, 3, "Leicester City")


def test_goals_from_events_match_every_score(connection):
    different = one_row(
        connection,
        """
        WITH goals AS (
            SELECT match_id, team_id, COUNT(*) AS goals
            FROM events
            WHERE (event_type = 'Shot' AND outcome = 'Goal') OR event_type = 'Own Goal For'
            GROUP BY match_id, team_id
        )
        SELECT COUNT(*)
        FROM team_matches
        LEFT JOIN goals USING (match_id, team_id)
        WHERE COALESCE(goals.goals, 0) <> team_matches.goals_for
        """,
    )
    assert different == (0,)


def test_home_and_away_sum_to_season(connection):
    rows = connection.execute(
        f"""
        SELECT scope, COUNT(*), SUM(points), SUM(goals_for), SUM(goals_against)
        FROM match_scopes
        JOIN team_matches USING (match_id, team_id)
        WHERE team_id = {LEICESTER_ID}
        GROUP BY scope
        """
    ).fetchall()
    totals = {row[0]: row[1:] for row in rows}
    assert totals["home"][0] == totals["away"][0] == 19
    assert tuple(h + a for h, a in zip(totals["home"], totals["away"])) == totals["all"]


def test_minutes_stay_within_full_match(connection):
    player_maximum = one_row(
        connection,
        """
        SELECT MAX(minutes) FROM (
            SELECT SUM(minutes) AS minutes FROM player_minutes GROUP BY match_id, player_id
        )
        """,
    )
    team_maximum = one_row(
        connection,
        """
        SELECT MAX(minutes) FROM (
            SELECT SUM(minutes) AS minutes FROM player_minutes GROUP BY match_id, team_id
        )
        """,
    )
    assert player_maximum[0] < 90.5
    assert team_maximum[0] < 992
