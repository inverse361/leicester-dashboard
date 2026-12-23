SELECT
    recoveries.*,
    players.player_name
FROM recoveries
LEFT JOIN players USING (match_id, team_id, player_id)
WHERE match_id = COALESCE($match_id, match_id)
    AND team_id = COALESCE($team_id, team_id)
ORDER BY match_id, event_index;
