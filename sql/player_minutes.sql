CREATE OR REPLACE TABLE player_minutes AS
WITH substitutions AS (
    SELECT match_id, player_id, minute * 60 + second AS substituted_second
    FROM events
    WHERE event_type = 'Substitution'
),
clipped AS (
    SELECT
        stints.match_id,
        stints.team_id,
        stints.player_id,
        stints.position,
        CASE
            WHEN stints.from_period = 1 THEN LEAST(stints.from_second, 45 * 60)
            ELSE GREATEST(stints.from_second, 45 * 60)
        END AS start_second,
        LEAST(
            CASE
                WHEN stints.to_second IS NULL THEN 90 * 60
                WHEN stints.to_period = 1 THEN LEAST(stints.to_second, 45 * 60)
                ELSE LEAST(stints.to_second, 90 * 60)
            END,
            COALESCE(players.sent_off_second, 90 * 60),
            COALESCE(substitutions.substituted_second, 90 * 60)
        ) AS end_second
    FROM stints
    JOIN players USING (match_id, team_id, player_id)
    LEFT JOIN substitutions USING (match_id, player_id)
),
stint_minutes AS (
    SELECT
        match_id, team_id, player_id,
        GREATEST(end_second - start_second, 0) / 60.0 AS minutes,
        CASE
            WHEN position = 'Goalkeeper' THEN 'Bramkarz'
            WHEN position LIKE '%Center Back' THEN 'Środkowy obrońca'
            WHEN position LIKE '%Back' THEN 'Boczny obrońca'
            WHEN position LIKE '%Attacking Midfield' THEN 'Ofensywny pomocnik'
            WHEN position LIKE '%Defensive Midfield' OR position LIKE '%Center Midfield' THEN 'Środkowy pomocnik'
            WHEN position LIKE '%Midfield' OR position LIKE '%Wing' THEN 'Skrzydłowy'
            ELSE 'Napastnik'
        END AS position_group
    FROM clipped
)
SELECT match_id, team_id, player_id, position_group, SUM(minutes) AS minutes
FROM stint_minutes
GROUP BY match_id, team_id, player_id, position_group;
