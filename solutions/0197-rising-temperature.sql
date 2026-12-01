-- 197. Rising Temperature
-- Pattern: self-join on "yesterday". Compare dates with DATEDIFF, never with id - 1.
SELECT today.id
FROM Weather today
JOIN Weather yesterday ON DATEDIFF(today.recordDate, yesterday.recordDate) = 1
WHERE today.temperature > yesterday.temperature;
