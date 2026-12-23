WITH team_values AS (
    SELECT
        match_scopes.scope,
        match_scopes.team_id,
        match_scopes.team,
        COUNT(*) AS opponent_recoveries,
        COUNT(*) FILTER (WHERE shot_in_window) AS opponent_shots,
        100.0 * COUNT(*) FILTER (WHERE shot_in_window) / COUNT(*) AS value
    FROM match_scopes
    JOIN recoveries
        ON recoveries.match_id = match_scopes.match_id
        AND recoveries.team_id = match_scopes.opponent_id
    GROUP BY match_scopes.scope, match_scopes.team_id, match_scopes.team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value) AS league_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
