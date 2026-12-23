WITH sources AS (
    SELECT * FROM (
        VALUES ('Corners and free kicks'), ('Penalties'), ('Counters'), ('Open play'), ('Own goals')
    ) AS names (source)
),
sides AS (
    SELECT match_id, team_id, source, is_goal, xg, 'scored' AS side FROM shots
    UNION ALL
    SELECT match_id, opponent_id AS team_id, source, is_goal, xg, 'conceded' AS side FROM shots
),
team_values AS (
    SELECT scope, side, team_id, source, COUNT(*) FILTER (WHERE is_goal) AS goals, SUM(xg) AS xg
    FROM sides
    JOIN match_scopes USING (match_id, team_id)
    GROUP BY scope, side, team_id, source
),
all_combinations AS (
    SELECT DISTINCT scope, side, team_id, sources.source
    FROM match_scopes
    CROSS JOIN (VALUES ('scored'), ('conceded')) AS side_names (side)
    CROSS JOIN sources
),
filled AS (
    SELECT scope, side, team_id, source, COALESCE(goals, 0) AS goals, COALESCE(xg, 0) AS xg
    FROM all_combinations
    LEFT JOIN team_values USING (scope, side, team_id, source)
),
shares AS (
    SELECT *, 100.0 * goals / SUM(goals) OVER (PARTITION BY scope, side, team_id) AS share
    FROM filled
)
SELECT
    *,
    AVG(goals) OVER same_source AS league_average,
    AVG(share) OVER same_source AS league_share,
    AVG(xg) OVER same_source AS league_xg,
    RANK() OVER (same_source ORDER BY goals DESC) AS league_rank,
    RANK() OVER (same_source ORDER BY xg DESC) AS xg_rank
FROM shares
WINDOW same_source AS (PARTITION BY scope, side, source)
ORDER BY scope, side, team_id, source;
