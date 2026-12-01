-- 584. Find Customer Referee
-- Pattern: three-valued logic. NULL <> 2 is NULL (not true), so NULL rows need their own test.
SELECT name
FROM Customer
WHERE referee_id <> 2 OR referee_id IS NULL;
