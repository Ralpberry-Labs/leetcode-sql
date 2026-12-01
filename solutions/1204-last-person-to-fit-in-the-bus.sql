-- 1204. Last Person to Fit in the Bus
-- Pattern: running total with SUM() OVER (ORDER BY ...).
SELECT person_name
FROM (
    SELECT person_name, turn,
           SUM(weight) OVER (ORDER BY turn) AS total_weight
    FROM Queue
) t
WHERE total_weight <= 1000
ORDER BY turn DESC
LIMIT 1;
