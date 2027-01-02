CREATE OR REPLACE TABLE receipts AS
WITH touches AS (
    SELECT
        match_id, event_index, period, second_in_period, team_id, player_id, event_type, sub_type, outcome,
        x, y, under_pressure,
        event_type = 'Ball Receipt*' AS is_receipt
    FROM events
    WHERE (event_type = 'Ball Receipt*' AND outcome IS NULL)
        OR (event_type = 'Dribble' AND outcome = 'Incomplete')
        OR event_type IN (
            'Pass', 'Shot', 'Clearance', 'Miscontrol', 'Dispossessed', 'Foul Won', 'Interception', 'Ball Recovery',
            'Own Goal Against', 'Half End', 'Referee Ball-Drop'
        )
),
with_next_end AS (
    SELECT
        *,
        MIN(event_index) FILTER (WHERE NOT is_receipt) OVER (
            PARTITION BY match_id ORDER BY event_index ROWS BETWEEN 1 FOLLOWING AND UNBOUNDED FOLLOWING
        ) AS end_index
    FROM touches
)
SELECT
    start.match_id,
    start.event_index,
    start.team_id,
    start.player_id,
    start.x,
    start.y,
    start.under_pressure,
    finish.second_in_period - start.second_in_period AS seconds,
    finish.event_type AS end_type,
    CASE
        WHEN finish.event_type = 'Pass' AND finish.outcome IN ('Unknown', 'Injury Clearance') THEN NULL
        ELSE finish.event_type IN ('Shot', 'Foul Won') OR (finish.event_type = 'Pass' AND finish.outcome IS NULL)
    END AS is_kept
FROM with_next_end AS start
JOIN touches AS finish
    ON finish.match_id = start.match_id
    AND finish.event_index = start.end_index
    AND finish.player_id = start.player_id
    AND finish.period = start.period
ANTI JOIN goalkeepers
    ON goalkeepers.match_id = start.match_id AND goalkeepers.player_id = start.player_id
WHERE start.is_receipt;
