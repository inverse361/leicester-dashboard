CREATE OR REPLACE TABLE goalkeepers AS
SELECT DISTINCT match_id, player_id
FROM player_minutes
WHERE position_group = 'Goalkeeper';
