WITH shot_totals AS (
    SELECT
        match_id,
        team_id,
        COUNT(*) FILTER (WHERE NOT is_own_goal) AS shots,
        SUM(xg) AS xg,
        MAX(xg) AS best_chance_xg,
        COUNT(*) FILTER (WHERE source = 'Counters') AS counter_shots
    FROM shots
    GROUP BY match_id, team_id
),
recovery_totals AS (
    SELECT
        match_id,
        team_id,
        COUNT(*) AS recoveries,
        COUNT(*) FILTER (WHERE shot_in_window) AS recoveries_to_shot,
        COUNT(*) FILTER (WHERE danger_in_window) AS dangerous_recoveries,
        SUM(xg_in_window) AS recovery_xg
    FROM recoveries
    GROUP BY match_id, team_id
),
pressing_totals AS (
    SELECT
        match_id,
        team_id,
        COUNT(*) FILTER (WHERE event_type = 'Pass' AND x <= ppda_pass_max_x) AS deep_passes,
        COUNT(*) FILTER (
            WHERE x >= pitch_length - ppda_pass_max_x
                AND (
                    event_type IN ('Interception', 'Dribbled Past')
                    OR (event_type = 'Duel' AND sub_type = 'Tackle')
                    OR (event_type = 'Foul Committed' AND NOT is_offensive)
                )
        ) AS high_defensive_actions
    FROM events
    CROSS JOIN settings
    GROUP BY match_id, team_id
)
SELECT
    team_matches.*,
    COALESCE(shots, 0) AS shots,
    COALESCE(xg, 0) AS xg,
    COALESCE(best_chance_xg, 0) AS best_chance_xg,
    COALESCE(counter_shots, 0) AS counter_shots,
    COALESCE(recoveries, 0) AS recoveries,
    COALESCE(recoveries_to_shot, 0) AS recoveries_to_shot,
    COALESCE(dangerous_recoveries, 0) AS dangerous_recoveries,
    COALESCE(recovery_xg, 0) AS recovery_xg,
    rival.deep_passes / own.high_defensive_actions AS ppda
FROM team_matches
JOIN pressing_totals AS own
    ON own.match_id = team_matches.match_id AND own.team_id = team_matches.team_id
JOIN pressing_totals AS rival
    ON rival.match_id = team_matches.match_id AND rival.team_id = team_matches.opponent_id
LEFT JOIN shot_totals
    ON shot_totals.match_id = team_matches.match_id AND shot_totals.team_id = team_matches.team_id
LEFT JOIN recovery_totals
    ON recovery_totals.match_id = team_matches.match_id AND recovery_totals.team_id = team_matches.team_id
ORDER BY match_date, match_id, venue DESC;
