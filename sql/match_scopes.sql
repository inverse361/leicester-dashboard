CREATE OR REPLACE TABLE match_scopes AS
SELECT match_id, team_id, team, opponent_id, 'all' AS scope
FROM team_matches
UNION ALL
SELECT match_id, team_id, team, opponent_id, venue AS scope
FROM team_matches;
