WITH match_passes AS (
    SELECT match_id, team_id, COUNT(*) AS passes
    FROM events
    WHERE event_type = 'Pass'
    GROUP BY match_id, team_id
),
team_values AS (
    SELECT
        scope,
        match_scopes.team_id,
        team,
        SUM(own.passes) AS passes,
        100.0 * SUM(own.passes) / SUM(own.passes + rival.passes) AS value
    FROM match_scopes
    JOIN match_passes AS own USING (match_id, team_id)
    JOIN match_passes AS rival
        ON rival.match_id = match_scopes.match_id AND rival.team_id = match_scopes.opponent_id
    GROUP BY scope, match_scopes.team_id, team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value DESC) AS league_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
