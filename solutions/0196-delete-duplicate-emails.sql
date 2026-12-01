-- 196. Delete Duplicate Emails
-- Pattern: keep MIN(id) per email. MySQL refuses to read the table it deletes from,
-- so the subquery is wrapped in a derived table (this also runs on PostgreSQL and SQLite).
DELETE FROM Person
WHERE id NOT IN (
    SELECT keep_id FROM (
        SELECT MIN(id) AS keep_id FROM Person GROUP BY email
    ) AS keepers
);
