-- 1070. Product Sales Analysis III
-- Pattern: RANK by year inside each product keeps every sale in the first year.
SELECT product_id, year AS first_year, quantity, price
FROM (
    SELECT product_id, year, quantity, price,
           RANK() OVER (PARTITION BY product_id ORDER BY year) AS rnk
    FROM Sales
) t
WHERE rnk = 1;
