-- 182. Duplicate Emails
-- Pattern: GROUP BY + HAVING filters groups, WHERE filters rows.
SELECT email AS Email
FROM Person
GROUP BY email
HAVING COUNT(*) > 1;
