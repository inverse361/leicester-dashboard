WITH team_values AS (
    SELECT
        scope,
        match_scopes.team_id,
        team,
        COUNT(*) AS passes,
        100.0 * COUNT(*) FILTER (WHERE SQRT((end_x - x) ** 2 + (end_y - y) ** 2) >= long_pass_length) / COUNT(*) AS value
    FROM match_scopes
    JOIN events USING (match_id, team_id)
    CROSS JOIN settings
    WHERE event_type = 'Pass'
    GROUP BY scope, match_scopes.team_id, team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value DESC) AS league_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
