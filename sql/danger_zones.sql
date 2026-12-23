WITH located AS (
    SELECT
        match_scopes.scope,
        recoveries.team_id,
        recoveries.danger_in_window,
        LEAST(FLOOR(x / (pitch_length / zone_columns)), zone_columns - 1)::INTEGER AS zone_column,
        LEAST(FLOOR(y / (pitch_width / zone_rows)), zone_rows - 1)::INTEGER AS zone_row
    FROM recoveries
    JOIN match_scopes USING (match_id, team_id)
    CROSS JOIN settings
),
team_zones AS (
    SELECT
        scope, team_id, zone_column, zone_row,
        COUNT(*) AS recoveries,
        COUNT(*) FILTER (WHERE danger_in_window) AS dangerous,
        100.0 * COUNT(*) FILTER (WHERE danger_in_window) / COUNT(*) AS value
    FROM located
    GROUP BY scope, team_id, zone_column, zone_row
)
SELECT
    *,
    AVG(value) OVER same_zone AS league_average,
    RANK() OVER (same_zone ORDER BY value DESC) AS league_rank
FROM team_zones
WINDOW same_zone AS (PARTITION BY scope, zone_column, zone_row)
ORDER BY scope, team_id, zone_column, zone_row;
