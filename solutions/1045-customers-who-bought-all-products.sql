-- 1045. Customers Who Bought All Products
-- Pattern: relational division. Count distinct products per customer and compare to the total.
SELECT customer_id
FROM Customer
GROUP BY customer_id
HAVING COUNT(DISTINCT product_key) = (SELECT COUNT(*) FROM Product);
