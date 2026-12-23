SELECT
    shots.*,
    COALESCE(players.player_name, 'Gol samobójczy') AS player_name,
    SUM(xg) OVER (PARTITION BY shots.team_id ORDER BY shots.event_index) AS xg_so_far
FROM shots
LEFT JOIN players USING (match_id, team_id, player_id)
WHERE match_id = $match_id
ORDER BY event_index;
