-- 178. Rank Scores
-- Pattern: DENSE_RANK leaves no gaps after ties. `rank` is a reserved word in MySQL 8, so quote it.
SELECT score,
       DENSE_RANK() OVER (ORDER BY score DESC) AS `rank`
FROM Scores
ORDER BY score DESC;
