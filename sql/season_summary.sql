WITH match_xg AS (
    SELECT
        match_id,
        team_id,
        SUM(xg) AS xg,
        SUM(xg) FILTER (WHERE NOT is_penalty) AS xg_without_penalties,
        COUNT(*) FILTER (WHERE NOT is_own_goal) AS shots
    FROM shots
    GROUP BY match_id, team_id
),
team_values AS (
    SELECT
        match_scopes.scope,
        match_scopes.team_id,
        match_scopes.team,
        COUNT(*) AS matches,
        SUM(points) AS points,
        COUNT(*) FILTER (WHERE points = 3) AS wins,
        COUNT(*) FILTER (WHERE points = 1) AS draws,
        COUNT(*) FILTER (WHERE points = 0) AS losses,
        SUM(goals_for) AS goals_for,
        SUM(goals_against) AS goals_against,
        SUM(own.xg) AS xg_for,
        SUM(own.xg_without_penalties) AS xg_without_penalties,
        SUM(rival.xg) AS xg_against,
        SUM(own.shots) AS shots_for,
        SUM(rival.shots) AS shots_against
    FROM match_scopes
    JOIN team_matches USING (match_id, team_id)
    LEFT JOIN match_xg AS own
        ON own.match_id = match_scopes.match_id AND own.team_id = match_scopes.team_id
    LEFT JOIN match_xg AS rival
        ON rival.match_id = match_scopes.match_id AND rival.team_id = match_scopes.opponent_id
    GROUP BY match_scopes.scope, match_scopes.team_id, match_scopes.team
)
SELECT
    *,
    RANK() OVER (same_scope ORDER BY points DESC) AS points_rank,
    RANK() OVER (same_scope ORDER BY goals_for DESC) AS goals_for_rank,
    RANK() OVER (same_scope ORDER BY goals_against) AS goals_against_rank,
    RANK() OVER (same_scope ORDER BY xg_for DESC) AS xg_for_rank,
    RANK() OVER (same_scope ORDER BY xg_without_penalties DESC) AS xg_without_penalties_rank,
    RANK() OVER (same_scope ORDER BY xg_against) AS xg_against_rank,
    AVG(points) OVER same_scope AS points_average
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, points_rank;
