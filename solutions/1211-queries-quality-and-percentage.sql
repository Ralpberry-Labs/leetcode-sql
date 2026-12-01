-- 1211. Queries Quality and Percentage
-- Pattern: multiply by 1.0 so integer division never truncates (SQLite and SQL Server do integer division).
SELECT query_name,
       ROUND(AVG(rating * 1.0 / position), 2) AS quality,
       ROUND(AVG(rating < 3) * 100, 2) AS poor_query_percentage
FROM Queries
WHERE query_name IS NOT NULL
GROUP BY query_name;
