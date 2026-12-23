CREATE OR REPLACE TABLE xt_zones AS
WITH actions AS (
    SELECT start_zone AS zone, FALSE AS is_shot, NULL AS xg
    FROM xt_moves
    UNION ALL
    SELECT
        LEAST(FLOOR(x / (pitch_length / xt_columns)), xt_columns - 1)::INTEGER * xt_rows
            + LEAST(FLOOR(y / (pitch_width / xt_rows)), xt_rows - 1)::INTEGER AS zone,
        TRUE AS is_shot,
        xg
    FROM events
    CROSS JOIN settings
    WHERE event_type = 'Shot' AND sub_type = 'Open Play'
)
SELECT
    zone,
    zone // xt_rows AS zone_column,
    zone % xt_rows AS zone_row,
    COUNT(*) AS actions,
    COUNT(*) FILTER (WHERE is_shot) AS shots,
    COUNT(*) FILTER (WHERE is_shot) / COUNT(*) AS shot_probability,
    COALESCE(AVG(xg), 0) AS xg_per_shot
FROM actions
CROSS JOIN settings
GROUP BY zone, xt_rows
ORDER BY zone;
