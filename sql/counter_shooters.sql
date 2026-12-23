WITH player_shots AS (
    SELECT player_id, COUNT(*) AS shots, COUNT(*) FILTER (WHERE is_goal) AS goals, SUM(xg) AS xg
    FROM shots
    WHERE team_id = $team_id AND source = 'Counters'
    GROUP BY player_id
),
names AS (
    SELECT DISTINCT player_id, player_name FROM players WHERE team_id = $team_id
)
SELECT player_name, shots, goals, xg, 100.0 * xg / SUM(xg) OVER () AS share
FROM player_shots
JOIN names USING (player_id)
ORDER BY xg DESC;
