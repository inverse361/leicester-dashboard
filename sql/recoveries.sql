CREATE OR REPLACE TABLE recoveries AS
WITH first_actions AS (
    SELECT match_id, spell_id, event_index, period, second_in_period, team_id, player_id, x, y, recovery_kind
    FROM ball_spells
    WHERE action_number = 1 AND recovery_kind IS NOT NULL
),
followed_actions AS (
    SELECT
        first_actions.match_id,
        first_actions.spell_id,
        actions.event_type,
        actions.xg,
        actions.outcome,
        actions.second_in_period - first_actions.second_in_period AS seconds_after,
        actions.event_type IN ('Pass', 'Carry', 'Dribble', 'Shot') AS shows_control,
        actions.event_type IN ('Pass', 'Carry')
            AND actions.outcome IS NULL
            AND actions.end_x >= settings.box_x
            AND actions.end_y BETWEEN settings.box_y_min AND settings.box_y_max
            AND NOT (actions.x >= settings.box_x AND actions.y BETWEEN settings.box_y_min AND settings.box_y_max)
            AS enters_box
    FROM first_actions
    JOIN ball_spells AS actions USING (match_id, spell_id)
    CROSS JOIN settings
),
spell_outcomes AS (
    SELECT
        match_id,
        spell_id,
        MIN(seconds_after) FILTER (WHERE event_type = 'Shot') AS seconds_to_shot,
        MIN(seconds_after) FILTER (WHERE event_type = 'Shot' OR enters_box) AS seconds_to_danger,
        SUM(xg) FILTER (WHERE event_type = 'Shot' AND seconds_after <= shot_window) AS xg_in_window,
        COUNT(*) FILTER (WHERE event_type = 'Shot' AND outcome = 'Goal' AND seconds_after <= shot_window) AS goals_in_window,
        BOOL_OR(shows_control) AS has_control
    FROM followed_actions
    CROSS JOIN settings
    GROUP BY match_id, spell_id
)
SELECT
    first_actions.*,
    spell_outcomes.seconds_to_shot,
    spell_outcomes.seconds_to_danger,
    COALESCE(spell_outcomes.seconds_to_shot <= settings.shot_window, FALSE) AS shot_in_window,
    COALESCE(spell_outcomes.seconds_to_danger <= settings.shot_window, FALSE) AS danger_in_window,
    COALESCE(spell_outcomes.xg_in_window, 0) AS xg_in_window,
    spell_outcomes.goals_in_window
FROM first_actions
JOIN spell_outcomes USING (match_id, spell_id)
CROSS JOIN settings
WHERE spell_outcomes.has_control;
