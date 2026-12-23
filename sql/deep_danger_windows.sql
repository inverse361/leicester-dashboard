WITH team_values AS (
    SELECT
        window_seconds,
        team_id,
        COUNT(*) AS recoveries,
        100.0 * COUNT(*) FILTER (WHERE seconds_to_danger <= window_seconds) / COUNT(*) AS value
    FROM recoveries
    CROSS JOIN shot_windows
    CROSS JOIN settings
    WHERE x < pitch_length / 3
    GROUP BY window_seconds, team_id
)
SELECT
    *,
    AVG(value) OVER same_window AS league_average,
    RANK() OVER (same_window ORDER BY value DESC) AS league_rank
FROM team_values
WINDOW same_window AS (PARTITION BY window_seconds)
ORDER BY window_seconds, league_rank;
