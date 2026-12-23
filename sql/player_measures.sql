WITH group_minutes AS (
    SELECT player_id, team_id, position_group, SUM(minutes) AS minutes
    FROM player_minutes
    GROUP BY player_id, team_id, position_group
),
player_totals AS (
    SELECT player_id, team_id, ROUND(SUM(minutes), 6) AS minutes, ARG_MAX(position_group, minutes) AS position_group
    FROM group_minutes
    GROUP BY player_id, team_id
),
recovery_counts AS (
    SELECT
        player_id,
        team_id,
        COUNT(*) AS recoveries,
        COUNT(*) FILTER (WHERE shot_in_window) AS recoveries_to_shot
    FROM recoveries
    GROUP BY player_id, team_id
),
fast_attack_actions AS (
    SELECT
        actions.player_id,
        actions.team_id,
        recoveries.match_id,
        recoveries.spell_id,
        SUM(actions.xg) FILTER (
            WHERE actions.event_type = 'Shot'
                AND actions.second_in_period - recoveries.second_in_period <= shot_window
        ) AS shot_xg
    FROM recoveries
    JOIN ball_spells AS actions USING (match_id, spell_id)
    CROSS JOIN settings
    WHERE recoveries.shot_in_window
        AND actions.second_in_period - recoveries.second_in_period <= shot_window
    GROUP BY actions.player_id, actions.team_id, recoveries.match_id, recoveries.spell_id
),
fast_attack_counts AS (
    SELECT player_id, team_id, COUNT(*) AS fast_attacks, SUM(COALESCE(shot_xg, 0)) AS fast_attack_xg
    FROM fast_attack_actions
    GROUP BY player_id, team_id
),
created_chances AS (
    SELECT passes.player_id, passes.team_id, SUM(assisted.xg) AS created_xg
    FROM events AS passes
    JOIN shots AS assisted
        ON assisted.match_id = passes.match_id
        AND assisted.event_id = passes.assisted_shot_id
    GROUP BY passes.player_id, passes.team_id
),
event_counts AS (
    SELECT
        player_id,
        team_id,
        COUNT(*) FILTER (WHERE event_type = 'Pressure') AS pressures,
        COUNT(*) FILTER (WHERE event_type IN ('Clearance', 'Block')) AS clearances_and_blocks,
        COUNT(*) FILTER (
            WHERE event_type IN ('Pass', 'Carry')
                AND outcome IS NULL
                AND end_x >= box_x
                AND end_y BETWEEN box_y_min AND box_y_max
                AND NOT (x >= box_x AND y BETWEEN box_y_min AND box_y_max)
        ) AS box_entries
    FROM events
    CROSS JOIN settings
    WHERE player_id IS NOT NULL
    GROUP BY player_id, team_id
),
xt_totals AS (
    SELECT player_id, team_id, SUM(reached.value - left_behind.value) AS xt
    FROM xt_moves
    JOIN xt_values AS left_behind ON left_behind.zone = xt_moves.start_zone
    JOIN xt_values AS reached ON reached.zone = xt_moves.end_zone
    WHERE is_completed
    GROUP BY player_id, team_id
),
names AS (
    SELECT player_id, team_id, ANY_VALUE(player_name) AS player_name, ANY_VALUE(jersey_number) AS jersey_number
    FROM players
    GROUP BY player_id, team_id
),
totals AS (
    SELECT
        player_totals.*,
        names.player_name,
        names.jersey_number,
        COALESCE(recoveries, 0) AS recoveries,
        COALESCE(recoveries_to_shot, 0) AS recoveries_to_shot,
        COALESCE(fast_attacks, 0) AS fast_attacks,
        COALESCE(fast_attack_xg, 0) AS fast_attack_xg,
        COALESCE(created_xg, 0) AS created_xg,
        COALESCE(box_entries, 0) AS box_entries,
        COALESCE(pressures, 0) AS pressures,
        COALESCE(clearances_and_blocks, 0) AS clearances_and_blocks,
        COALESCE(xt, 0) AS xt
    FROM player_totals
    JOIN names USING (player_id, team_id)
    LEFT JOIN recovery_counts USING (player_id, team_id)
    LEFT JOIN fast_attack_counts USING (player_id, team_id)
    LEFT JOIN created_chances USING (player_id, team_id)
    LEFT JOIN event_counts USING (player_id, team_id)
    LEFT JOIN xt_totals USING (player_id, team_id)
    WHERE minutes > 0
),
long AS (
    UNPIVOT totals
    ON recoveries, recoveries_to_shot, fast_attacks, fast_attack_xg::DOUBLE AS fast_attack_xg,
        created_xg::DOUBLE AS created_xg, box_entries, pressures, clearances_and_blocks, xt
    INTO NAME measure VALUE total
),
per_90 AS (
    SELECT *, 90 * total / minutes AS value, minutes >= min_minutes AS has_enough_minutes
    FROM long
    CROSS JOIN settings
)
SELECT
    player_id,
    team_id,
    player_name,
    jersey_number,
    position_group,
    minutes,
    measure,
    total,
    value,
    has_enough_minutes,
    CASE WHEN has_enough_minutes THEN 100 * PERCENT_RANK() OVER (same_group ORDER BY value) END AS percentile,
    CASE WHEN has_enough_minutes THEN RANK() OVER (same_group ORDER BY value DESC) END AS league_rank,
    CASE WHEN has_enough_minutes THEN COUNT(*) OVER same_group END AS peers
FROM per_90
WINDOW same_group AS (PARTITION BY position_group, measure, has_enough_minutes)
ORDER BY player_name, measure;
