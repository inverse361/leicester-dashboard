WITH team_values AS (
    SELECT scope, team_id, team, COUNT(*) AS recoveries_with_shot, MEDIAN(seconds_to_shot) AS value
    FROM recoveries
    JOIN match_scopes USING (match_id, team_id)
    WHERE seconds_to_shot IS NOT NULL
    GROUP BY scope, team_id, team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value) AS league_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
