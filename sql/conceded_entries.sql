WITH entries AS (
    SELECT
        match_scopes.scope,
        match_scopes.team_id,
        LEAST(FLOOR(x / (pitch_length / zone_columns)), zone_columns - 1)::INTEGER AS zone_column,
        LEAST(FLOOR(y / (pitch_width / zone_rows)), zone_rows - 1)::INTEGER AS zone_row
    FROM match_scopes
    JOIN events
        ON events.match_id = match_scopes.match_id
        AND events.team_id = match_scopes.opponent_id
    CROSS JOIN settings
    WHERE events.event_type IN ('Pass', 'Carry')
        AND events.outcome IS NULL
        AND events.end_x >= box_x
        AND events.end_y BETWEEN box_y_min AND box_y_max
        AND NOT (events.x >= box_x AND events.y BETWEEN box_y_min AND box_y_max)
),
team_zones AS (
    SELECT scope, team_id, zone_column, zone_row, COUNT(*) AS value
    FROM entries
    GROUP BY scope, team_id, zone_column, zone_row
),
zones AS (
    SELECT zone_column::INTEGER AS zone_column, zone_row::INTEGER AS zone_row
    FROM settings
    CROSS JOIN range(zone_columns) AS column_numbers (zone_column)
    CROSS JOIN range(zone_rows) AS row_numbers (zone_row)
),
all_combinations AS (
    SELECT DISTINCT scope, team_id, zone_column, zone_row
    FROM match_scopes
    CROSS JOIN zones
),
filled AS (
    SELECT scope, team_id, zone_column, zone_row, COALESCE(value, 0) AS value
    FROM all_combinations
    LEFT JOIN team_zones USING (scope, team_id, zone_column, zone_row)
)
SELECT
    *,
    AVG(value) OVER same_zone AS league_average,
    RANK() OVER (same_zone ORDER BY value DESC) AS league_rank
FROM filled
WINDOW same_zone AS (PARTITION BY scope, zone_column, zone_row)
ORDER BY scope, team_id, zone_column, zone_row;
