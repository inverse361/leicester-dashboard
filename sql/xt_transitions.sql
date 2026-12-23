CREATE OR REPLACE TABLE xt_transitions AS
SELECT
    start_zone,
    end_zone,
    COUNT(*) AS moves,
    COUNT(*) / ANY_VALUE(xt_zones.actions) AS probability
FROM xt_moves
JOIN xt_zones ON xt_zones.zone = xt_moves.start_zone
WHERE is_completed
GROUP BY start_zone, end_zone
ORDER BY start_zone, end_zone;
