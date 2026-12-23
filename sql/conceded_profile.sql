WITH opponent_events AS (
    SELECT match_scopes.scope, match_scopes.team_id, events.*
    EXCLUDE (team_id)
    FROM match_scopes
    JOIN events
        ON events.match_id = match_scopes.match_id
        AND events.team_id = match_scopes.opponent_id
    WHERE events.event_type IN ('Pass', 'Shot')
),
wide AS (
    SELECT
        scope,
        team_id,
        COUNT(*) FILTER (WHERE is_cross AND outcome IS NULL) AS completed_crosses,
        SUM(xg) FILTER (WHERE body_part = 'Head') AS headed_xg,
        SUM(xg) FILTER (WHERE play_pattern = 'From Corner') AS corner_xg,
        COUNT(*) FILTER (WHERE event_type = 'Shot') AS shots
    FROM opponent_events
    GROUP BY scope, team_id
),
long AS (
    SELECT scope, team_id, 'Accurate crosses by opponents' AS measure, completed_crosses::DOUBLE AS value FROM wide
    UNION ALL
    SELECT scope, team_id, 'Opponent xG from headers', headed_xg FROM wide
    UNION ALL
    SELECT scope, team_id, 'Opponent xG from corners', corner_xg FROM wide
    UNION ALL
    SELECT scope, team_id, 'Opponent shots', shots FROM wide
)
SELECT
    *,
    AVG(value) OVER same_measure AS league_average,
    RANK() OVER (same_measure ORDER BY value DESC) AS league_rank
FROM long
WINDOW same_measure AS (PARTITION BY scope, measure)
ORDER BY scope, measure, league_rank;
