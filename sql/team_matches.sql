CREATE OR REPLACE TABLE team_matches AS
WITH both_sides AS (
    SELECT
        match_id, match_date, match_week, 'home' AS venue,
        home_team_id AS team_id, home_team AS team,
        away_team_id AS opponent_id, away_team AS opponent,
        home_score AS goals_for, away_score AS goals_against
    FROM matches
    UNION ALL
    SELECT
        match_id, match_date, match_week, 'away' AS venue,
        away_team_id, away_team,
        home_team_id, home_team,
        away_score, home_score
    FROM matches
)
SELECT
    *,
    CASE
        WHEN goals_for > goals_against THEN 3
        WHEN goals_for = goals_against THEN 1
        ELSE 0
    END AS points
FROM both_sides;
