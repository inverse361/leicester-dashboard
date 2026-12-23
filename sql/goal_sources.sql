WITH sources AS (
    SELECT * FROM (
        VALUES ('Corners and free kicks'), ('Penalties'), ('Counters'), ('Open play'), ('Own goals')
    ) AS names (source)
),
sides AS (
    SELECT match_id, team_id, source, is_goal, 'scored' AS side FROM shots
    UNION ALL
    SELECT match_id, opponent_id AS team_id, source, is_goal, 'conceded' AS side FROM shots
),
team_values AS (
    SELECT scope, side, team_id, source, COUNT(*) FILTER (WHERE is_goal) AS goals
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
    SELECT scope, side, team_id, source, COALESCE(goals, 0) AS goals
    FROM all_combinations
    LEFT JOIN team_values USING (scope, side, team_id, source)
)
SELECT
    *,
    AVG(goals) OVER same_source AS league_average,
    RANK() OVER (same_source ORDER BY goals DESC) AS league_rank
FROM filled
WINDOW same_source AS (PARTITION BY scope, side, source)
ORDER BY scope, side, team_id, source;
