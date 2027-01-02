WITH team_values AS (
    SELECT
        scope,
        team_id,
        team,
        SUM(meters_forward) FILTER (WHERE is_completed) / SUM(seconds) FILTER (WHERE is_completed) AS value,
        SUM(meters_forward) / SUM(seconds) AS all_moves_speed
    FROM forward_moves
    JOIN match_scopes USING (match_id, team_id)
    GROUP BY scope, team_id, team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value DESC) AS league_rank,
    AVG(all_moves_speed) OVER same_scope AS all_moves_average,
    RANK() OVER (same_scope ORDER BY all_moves_speed DESC) AS all_moves_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
