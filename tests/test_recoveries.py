from src.config import LEICESTER_ID, SHOT_WINDOW


def scalar(connection, query):
    return connection.execute(query).fetchone()[0]


def test_each_recovery_is_counted_once(connection):
    total = scalar(connection, "SELECT COUNT(*) FROM recoveries")
    unique = scalar(connection, "SELECT COUNT(*) FROM (SELECT DISTINCT match_id, spell_id FROM recoveries)")
    assert total == unique


def test_spell_belongs_to_one_team_and_one_period(connection):
    mixed = scalar(
        connection,
        """
        SELECT COUNT(*) FROM (
            SELECT match_id, spell_id
            FROM ball_spells
            GROUP BY match_id, spell_id
            HAVING COUNT(DISTINCT team_id) > 1 OR COUNT(DISTINCT period) > 1
        )
        """,
    )
    assert mixed == 0


def test_longer_window_never_gives_fewer_shots(connection):
    counts = [
        scalar(connection, f"SELECT COUNT(*) FROM recoveries WHERE seconds_to_shot <= {seconds}")
        for seconds in (10, 15, 20)
    ]
    assert counts == sorted(counts)


def test_shot_counts_as_danger(connection):
    query = "SELECT COUNT(*) FROM recoveries WHERE shot_in_window AND NOT danger_in_window"
    assert scalar(connection, query) == 0


def test_window_flag_agrees_with_raw_events(connection):
    different = scalar(
        connection,
        f"""
        WITH raw_shots AS (
            SELECT DISTINCT recoveries.match_id, recoveries.spell_id
            FROM recoveries
            JOIN events AS shots
                ON shots.match_id = recoveries.match_id
                AND shots.team_id = recoveries.team_id
                AND shots.period = recoveries.period
                AND shots.event_type = 'Shot'
                AND shots.second_in_period - recoveries.second_in_period BETWEEN 0 AND {SHOT_WINDOW}
            WHERE shots.event_index > recoveries.event_index
        )
        SELECT COUNT(*)
        FROM recoveries
        LEFT JOIN raw_shots USING (match_id, spell_id)
        WHERE recoveries.team_id = {LEICESTER_ID}
            AND shot_in_window AND raw_shots.spell_id IS NULL
        """,
    )
    assert different == 0
