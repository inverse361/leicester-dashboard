WITH recovery_goals AS (
    SELECT match_id, team_id, SUM(goals_in_window) AS goals
    FROM recoveries
    GROUP BY match_id, team_id
),
team_values AS (
    SELECT
        scope,
        match_scopes.team_id,
        match_scopes.team,
        SUM(recovery_goals.goals) AS value,
        SUM(goals_for) AS all_goals
    FROM match_scopes
    JOIN recovery_goals USING (match_id, team_id)
    JOIN team_matches USING (match_id, team_id)
    GROUP BY scope, match_scopes.team_id, match_scopes.team
)
SELECT
    *,
    100.0 * value / all_goals AS share,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value DESC) AS league_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
