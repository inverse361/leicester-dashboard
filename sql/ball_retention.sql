WITH team_values AS (
    SELECT
        scope,
        team_id,
        team,
        COUNT(*) FILTER (WHERE under_pressure) AS pressed_receipts,
        100.0 * COUNT(*) FILTER (WHERE is_kept AND under_pressure)
            / COUNT(is_kept) FILTER (WHERE under_pressure) AS value,
        100.0 * COUNT(*) FILTER (WHERE is_kept AND NOT under_pressure)
            / COUNT(is_kept) FILTER (WHERE NOT under_pressure) AS unpressed_value
    FROM receipts
    JOIN match_scopes USING (match_id, team_id)
    GROUP BY scope, team_id, team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value DESC) AS league_rank,
    AVG(unpressed_value) OVER same_scope AS unpressed_average,
    RANK() OVER (same_scope ORDER BY unpressed_value DESC) AS unpressed_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
