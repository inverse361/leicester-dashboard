WITH counters AS (
    SELECT
        match_id,
        possession_team_id AS team_id,
        COUNT(DISTINCT possession) AS counters
    FROM events
    WHERE play_pattern = 'From Counter'
    GROUP BY match_id, possession_team_id
),
match_shots AS (
    SELECT
        match_id,
        team_id,
        SUM(xg) FILTER (WHERE NOT is_penalty) AS xg_without_penalties,
        SUM(xg) FILTER (WHERE source = 'Counters') AS counter_xg,
        COUNT(*) FILTER (WHERE source = 'Counters') AS counter_shots,
        COUNT(*) FILTER (WHERE source = 'Counters' AND is_goal) AS counter_goals
    FROM shots
    GROUP BY match_id, team_id
),
team_values AS (
    SELECT
        scope,
        match_scopes.team_id,
        team,
        COUNT(*) AS matches,
        SUM(COALESCE(counters, 0)) AS counters,
        SUM(COALESCE(counter_shots, 0)) AS counter_shots,
        SUM(COALESCE(counter_goals, 0)) AS counter_goals,
        SUM(COALESCE(counter_xg, 0)) AS counter_xg,
        SUM(COALESCE(xg_without_penalties, 0)) AS xg_without_penalties
    FROM match_scopes
    LEFT JOIN counters USING (match_id, team_id)
    LEFT JOIN match_shots USING (match_id, team_id)
    GROUP BY scope, match_scopes.team_id, team
),
rates AS (
    SELECT
        *,
        100.0 * counter_xg / xg_without_penalties AS value,
        counters / matches AS counters_per_match,
        counter_shots / matches AS counter_shots_per_match
    FROM team_values
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value DESC) AS league_rank,
    AVG(counters_per_match) OVER same_scope AS counters_average,
    RANK() OVER (same_scope ORDER BY counters_per_match DESC) AS counters_rank,
    AVG(counter_shots_per_match) OVER same_scope AS counter_shots_average,
    RANK() OVER (same_scope ORDER BY counter_shots_per_match DESC) AS counter_shots_rank
FROM rates
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
