WITH team_values AS (
    SELECT
        scope,
        match_scopes.team_id,
        team,
        COUNT(*) AS shots,
        AVG(xg) AS value
    FROM match_scopes
    JOIN events USING (match_id, team_id)
    WHERE event_type = 'Shot' AND sub_type = 'Open Play'
    GROUP BY scope, match_scopes.team_id, team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value DESC) AS league_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
