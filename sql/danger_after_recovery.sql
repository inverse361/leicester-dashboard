WITH team_values AS (
    SELECT
        scope, team_id, team,
        COUNT(*) AS recoveries,
        100.0 * COUNT(*) FILTER (WHERE danger_in_window) / COUNT(*) AS value
    FROM recoveries
    JOIN match_scopes USING (match_id, team_id)
    GROUP BY scope, team_id, team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value DESC) AS league_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
