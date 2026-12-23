WITH opponent_passes AS (
    SELECT match_id, team_id AS opponent_id, COUNT(*) AS passes
    FROM events, settings
    WHERE event_type = 'Pass' AND x <= ppda_pass_max_x
    GROUP BY match_id, team_id
),
defensive_actions AS (
    SELECT match_id, team_id, COUNT(*) AS actions
    FROM events, settings
    WHERE x >= pitch_length - ppda_pass_max_x
        AND (
            event_type IN ('Interception', 'Dribbled Past')
            OR (event_type = 'Duel' AND sub_type = 'Tackle')
            OR (event_type = 'Foul Committed' AND NOT is_offensive)
        )
    GROUP BY match_id, team_id
),
team_values AS (
    SELECT
        scope,
        match_scopes.team_id,
        team,
        SUM(passes) AS passes,
        SUM(actions) AS actions,
        SUM(passes) / SUM(actions) AS value
    FROM match_scopes
    JOIN opponent_passes USING (match_id, opponent_id)
    JOIN defensive_actions USING (match_id, team_id)
    GROUP BY scope, match_scopes.team_id, team
)
SELECT
    *,
    AVG(value) OVER same_scope AS league_average,
    RANK() OVER (same_scope ORDER BY value) AS league_rank
FROM team_values
WINDOW same_scope AS (PARTITION BY scope)
ORDER BY scope, league_rank;
