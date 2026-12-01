-- 620. Not Boring Movies
-- Pattern: id % 2 works in MySQL, PostgreSQL and SQLite (MOD() is not available everywhere).
SELECT id, movie, description, rating
FROM Cinema
WHERE id % 2 = 1 AND description <> 'boring'
ORDER BY rating DESC;
