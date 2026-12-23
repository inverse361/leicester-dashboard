WITH both_sides AS (
    SELECT scope, match_scopes.team_id, 'own recoveries' AS side, recoveries.x, danger_in_window, shot_in_window, xg_in_window
    FROM match_scopes
    JOIN recoveries USING (match_id, team_id)
    UNION ALL
    SELECT scope, match_scopes.team_id, 'opponent recoveries' AS side, recoveries.x, danger_in_window, shot_in_window, xg_in_window
    FROM match_scopes
    JOIN recoveries
        ON recoveries.match_id = match_scopes.match_id
        AND recoveries.team_id = match_scopes.opponent_id
),
team_values AS (
    SELECT
        scope,
        side,
        CASE
            WHEN x < pitch_length / 3 THEN 'defensive third'
            WHEN x < 2 * pitch_length / 3 THEN 'middle third'
            ELSE 'attacking third'
        END AS third,
        team_id,
        COUNT(*) AS recoveries,
        COUNT(*) FILTER (WHERE danger_in_window) AS dangerous,
        COUNT(*) FILTER (WHERE shot_in_window) AS with_shot,
        SUM(xg_in_window) AS xg,
        100.0 * COUNT(*) FILTER (WHERE danger_in_window) / COUNT(*) AS value
    FROM both_sides
    CROSS JOIN settings
    GROUP BY ALL
)
SELECT
    *,
    AVG(value) OVER same_group AS league_average,
    RANK() OVER (same_group ORDER BY value DESC) AS league_rank
FROM team_values
WINDOW same_group AS (PARTITION BY scope, side, third)
ORDER BY scope, side, third, league_rank;
