WITH team_values AS (
    SELECT
        scope,
        match_scopes.team_id,
        team,
        COUNT(*) AS recoveries,
        COUNT(*) / COUNT(DISTINCT match_id) AS value
    FROM match_scopes
    JOIN recoveries USING (match_id, team_id)
    GROUP BY scope, match_scopes.team_id, team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value DESC) AS league_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
