WITH shot_moments AS (
    SELECT recoveries.match_id, recoveries.spell_id, MAX(actions.event_index) AS shot_index
    FROM recoveries
    JOIN ball_spells AS actions USING (match_id, spell_id)
    CROSS JOIN settings
    WHERE actions.event_type = 'Shot'
        AND actions.second_in_period - recoveries.second_in_period <= shot_window
    GROUP BY recoveries.match_id, recoveries.spell_id
),
names AS (
    SELECT DISTINCT match_id, player_id, player_name FROM players
)
SELECT
    recoveries.match_id,
    recoveries.spell_id,
    team_matches.venue,
    team_matches.opponent,
    team_matches.match_date,
    recoveries.recovery_kind,
    recoveries.seconds_to_shot,
    recoveries.goals_in_window > 0 AS is_goal,
    recoveries.xg_in_window AS xg,
    actions.action_number,
    actions.event_type,
    names.player_name,
    actions.x,
    actions.y,
    actions.end_x,
    actions.end_y
FROM recoveries
JOIN team_matches USING (match_id, team_id)
JOIN shot_moments USING (match_id, spell_id)
JOIN ball_spells AS actions
    ON actions.match_id = recoveries.match_id
    AND actions.spell_id = recoveries.spell_id
    AND actions.event_index <= shot_moments.shot_index
LEFT JOIN names
    ON names.match_id = actions.match_id
    AND names.player_id = actions.player_id
WHERE recoveries.team_id = $team_id
    AND recoveries.shot_in_window
ORDER BY recoveries.match_id, recoveries.spell_id, actions.action_number;
