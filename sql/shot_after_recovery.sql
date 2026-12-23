WITH definitions AS (
    SELECT * FROM (VALUES ('full'), ('without first-touch passes')) AS names (definition)
),
team_values AS (
    SELECT
        match_scopes.scope,
        definitions.definition,
        shot_windows.window_seconds,
        match_scopes.team_id,
        match_scopes.team,
        COUNT(*) AS recoveries,
        COUNT(*) FILTER (WHERE seconds_to_shot <= window_seconds) AS recoveries_with_shot
    FROM recoveries
    JOIN match_scopes USING (match_id, team_id)
    CROSS JOIN shot_windows
    CROSS JOIN definitions
    WHERE definition = 'full' OR recovery_kind <> 'first-touch pass'
    GROUP BY ALL
),
shares AS (
    SELECT *, 100.0 * recoveries_with_shot / recoveries AS value
    FROM team_values
)
SELECT
    *,
    AVG(value) OVER same_group AS league_average,
    RANK() OVER (same_group ORDER BY value DESC) AS league_rank
FROM shares
WINDOW same_group AS (PARTITION BY scope, definition, window_seconds)
ORDER BY scope, definition, window_seconds, league_rank;
