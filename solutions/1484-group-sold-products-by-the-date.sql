-- 1484. Group Sold Products By The Date
-- Pattern: string aggregation. MySQL: GROUP_CONCAT(... SEPARATOR ','),
-- PostgreSQL: STRING_AGG(DISTINCT product, ',' ORDER BY product).
SELECT sell_date,
       COUNT(DISTINCT product) AS num_sold,
       GROUP_CONCAT(DISTINCT product ORDER BY product SEPARATOR ',') AS products
FROM Activities
GROUP BY sell_date
ORDER BY sell_date;
