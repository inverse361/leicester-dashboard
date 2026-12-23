WITH match_passes AS (
    SELECT match_id, team_id, COUNT(*) AS passes
    FROM events
    WHERE event_type = 'Pass'
    GROUP BY match_id, team_id
),
match_shares AS (
    SELECT
        match_id,
        team_id,
        100.0 * passes / SUM(passes) OVER (PARTITION BY match_id) AS share
    FROM match_passes
),
team_values AS (
    SELECT scope, match_scopes.team_id, team, AVG(share) AS value
    FROM match_scopes
    JOIN match_shares USING (match_id, team_id)
    GROUP BY scope, match_scopes.team_id, team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value DESC) AS league_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
