WITH shot_moments AS (
    SELECT recoveries.match_id, recoveries.spell_id, MAX(actions.event_index) AS shot_index
    FROM recoveries
    JOIN ball_spells AS actions USING (match_id, spell_id)
    CROSS JOIN settings
    WHERE actions.event_type = 'Shot'
        AND actions.second_in_period - recoveries.second_in_period <= shot_window
    GROUP BY recoveries.match_id, recoveries.spell_id
),
touches AS (
    SELECT
        recoveries.match_id,
        recoveries.spell_id,
        recoveries.xg_in_window,
        recoveries.goals_in_window,
        actions.event_index,
        actions.player_id,
        LAG(actions.player_id) OVER (
            PARTITION BY recoveries.match_id, recoveries.spell_id
            ORDER BY actions.event_index
        ) AS previous_player_id
    FROM recoveries
    JOIN shot_moments USING (match_id, spell_id)
    JOIN ball_spells AS actions USING (match_id, spell_id)
    WHERE recoveries.team_id = $team_id
        AND recoveries.shot_in_window
        AND actions.event_index <= shot_moments.shot_index
),
chains AS (
    SELECT
        match_id,
        spell_id,
        STRING_AGG(player_name, ' → ' ORDER BY event_index) AS chain,
        ARG_MIN(player_name, event_index) AS recovered_by,
        ARG_MAX(player_name, event_index) AS shot_by,
        COUNT(*) AS players_in_chain,
        ANY_VALUE(xg_in_window) AS xg,
        ANY_VALUE(goals_in_window) AS goals
    FROM touches
    JOIN players USING (match_id, player_id)
    WHERE previous_player_id IS DISTINCT FROM player_id
    GROUP BY match_id, spell_id
)
SELECT
    chain,
    recovered_by,
    shot_by,
    players_in_chain,
    COUNT(*) AS times,
    SUM(goals) AS goals,
    SUM(xg) AS xg
FROM chains
GROUP BY chain, recovered_by, shot_by, players_in_chain
ORDER BY times DESC, xg DESC;
