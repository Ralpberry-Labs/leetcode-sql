-- 619. Biggest Single Number
-- Pattern: MAX over an empty set returns NULL, which is exactly the required output.
SELECT MAX(num) AS num
FROM (
    SELECT num FROM MyNumbers GROUP BY num HAVING COUNT(*) = 1
) singles;
