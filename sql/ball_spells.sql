CREATE OR REPLACE TABLE ball_spells AS
WITH ball_actions AS (
    SELECT
        match_id, event_id, event_index, period, second_in_period,
        team_id, player_id, event_type, sub_type, outcome,
        x, y, end_x, end_y, xg, recipient_id, play_pattern,
        CASE
            WHEN event_type = 'Ball Recovery' THEN 'zebranie piłki'
            WHEN event_type = 'Interception' THEN 'przechwyt'
            WHEN event_type = 'Duel' THEN 'odbiór w pojedynku'
            WHEN event_type = 'Pass' AND sub_type IN ('Recovery', 'Interception') AND outcome IS NULL
                THEN 'pierwszy kontakt'
        END AS recovery_kind,
        event_type = 'Referee Ball-Drop'
            OR COALESCE(sub_type IN ('Throw-in', 'Free Kick', 'Corner', 'Goal Kick', 'Kick Off', 'Penalty'), FALSE)
            AS is_restart
    FROM events
    WHERE event_type IN ('Pass', 'Carry', 'Shot', 'Clearance', 'Referee Ball-Drop')
        OR (event_type = 'Dribble' AND outcome = 'Complete')
        OR (event_type = 'Ball Recovery' AND NOT recovery_failure)
        OR (event_type = 'Interception' AND outcome IN ('Won', 'Success In Play', 'Success Out'))
        OR (event_type = 'Duel' AND sub_type = 'Tackle' AND outcome IN ('Won', 'Success In Play', 'Success Out'))
),
spell_starts AS (
    SELECT
        *,
        CASE
            WHEN is_restart THEN 1
            WHEN team_id = LAG(team_id) OVER match_order
                AND period = LAG(period) OVER match_order THEN 0
            ELSE 1
        END AS starts_spell
    FROM ball_actions
    WINDOW match_order AS (PARTITION BY match_id ORDER BY event_index)
),
numbered AS (
    SELECT
        *,
        SUM(starts_spell) OVER (PARTITION BY match_id ORDER BY event_index) AS spell_id
    FROM spell_starts
)
SELECT
    *,
    ROW_NUMBER() OVER (PARTITION BY match_id, spell_id ORDER BY event_index) AS action_number
FROM numbered;
