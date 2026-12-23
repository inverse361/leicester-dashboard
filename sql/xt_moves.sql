CREATE OR REPLACE TABLE xt_moves AS
SELECT
    events.match_id,
    events.event_index,
    events.team_id,
    events.player_id,
    events.event_type,
    events.outcome IS NULL AS is_completed,
    LEAST(FLOOR(x / (pitch_length / xt_columns)), xt_columns - 1)::INTEGER * xt_rows
        + LEAST(FLOOR(y / (pitch_width / xt_rows)), xt_rows - 1)::INTEGER AS start_zone,
    LEAST(FLOOR(end_x / (pitch_length / xt_columns)), xt_columns - 1)::INTEGER * xt_rows
        + LEAST(FLOOR(end_y / (pitch_width / xt_rows)), xt_rows - 1)::INTEGER AS end_zone
FROM events
CROSS JOIN settings
WHERE events.event_type = 'Carry'
    OR (
        events.event_type = 'Pass'
        AND COALESCE(events.sub_type NOT IN ('Corner', 'Free Kick', 'Throw-in', 'Goal Kick', 'Kick Off'), TRUE)
    );
