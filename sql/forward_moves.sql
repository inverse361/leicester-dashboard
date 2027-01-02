CREATE OR REPLACE TABLE forward_moves AS
SELECT
    events.match_id,
    events.event_index,
    events.team_id,
    events.player_id,
    events.x,
    events.y,
    events.outcome IS NULL AS is_completed,
    (events.end_x - events.x) * pitch_length_meters / pitch_length AS meters_forward,
    events.duration AS seconds
FROM events
ANTI JOIN goalkeepers USING (match_id, player_id)
CROSS JOIN settings
WHERE events.event_type IN ('Pass', 'Carry')
    AND events.duration > 0
    AND COALESCE(events.sub_type NOT IN ('Corner', 'Free Kick', 'Throw-in', 'Goal Kick', 'Kick Off'), TRUE);
