WITH team_values AS (
    SELECT
        scope,
        team_id,
        CASE
            WHEN x < pitch_length / 3 THEN 'defensive third'
            WHEN x < 2 * pitch_length / 3 THEN 'middle third'
            ELSE 'attacking third'
        END AS third,
        COUNT(*) AS receipts,
        MEDIAN(seconds) AS value
    FROM receipts
    JOIN match_scopes USING (match_id, team_id)
    CROSS JOIN settings
    GROUP BY ALL
)
SELECT
    *,
    AVG(value) OVER same_third AS league_average,
    RANK() OVER (same_third ORDER BY value) AS league_rank
FROM team_values
WINDOW same_third AS (PARTITION BY scope, third)
ORDER BY scope, third, league_rank;
