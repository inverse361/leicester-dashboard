WITH player_totals AS (
    SELECT player_id, team_id, ROUND(SUM(minutes), 6) AS minutes, ARG_MAX(position_group, minutes) AS position_group
    FROM (
        SELECT player_id, team_id, position_group, SUM(minutes) AS minutes
        FROM player_minutes
        GROUP BY player_id, team_id, position_group
    )
    GROUP BY player_id, team_id
),
names AS (
    SELECT player_id, team_id, ANY_VALUE(player_name) AS player_name
    FROM players
    GROUP BY player_id, team_id
),
receipt_values AS (
    SELECT
        player_id,
        team_id,
        COUNT(*) AS receipts,
        MEDIAN(seconds) AS seconds_on_ball,
        COUNT(*) FILTER (WHERE under_pressure) AS pressed_receipts,
        100.0 * COUNT(*) FILTER (WHERE is_kept AND under_pressure)
            / COUNT(is_kept) FILTER (WHERE under_pressure) AS kept_under_pressure
    FROM receipts
    GROUP BY player_id, team_id
)
SELECT
    player_id,
    team_id,
    player_name,
    position_group,
    minutes,
    receipts,
    seconds_on_ball,
    pressed_receipts,
    kept_under_pressure
FROM receipt_values
JOIN player_totals USING (player_id, team_id)
JOIN names USING (player_id, team_id)
CROSS JOIN settings
WHERE minutes >= min_minutes AND pressed_receipts >= min_pressed_receipts
ORDER BY team_id, player_name;
