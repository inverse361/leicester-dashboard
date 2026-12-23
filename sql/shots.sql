CREATE OR REPLACE TABLE shots AS
SELECT
    events.match_id,
    events.event_id,
    events.event_index,
    events.team_id,
    team_matches.opponent_id,
    events.player_id,
    events.period,
    events.minute,
    events.second,
    events.x,
    events.y,
    COALESCE(events.xg, 0) AS xg,
    events.outcome,
    events.event_type = 'Own Goal For' AS is_own_goal,
    events.event_type = 'Own Goal For' OR events.outcome = 'Goal' AS is_goal,
    COALESCE(events.sub_type = 'Penalty', FALSE) AS is_penalty,
    CASE
        WHEN events.event_type = 'Own Goal For' THEN 'Own goals'
        WHEN events.sub_type = 'Penalty' THEN 'Penalties'
        WHEN events.play_pattern IN ('From Corner', 'From Free Kick') THEN 'Corners and free kicks'
        WHEN events.play_pattern = 'From Counter' THEN 'Counters'
        ELSE 'Open play'
    END AS source
FROM events
JOIN team_matches USING (match_id, team_id)
WHERE events.event_type IN ('Shot', 'Own Goal For');
