-- 183. Customers Who Never Order
-- Pattern: anti-join. NOT EXISTS is safe even if Orders.customerId contained NULLs (NOT IN is not).
SELECT c.name AS Customers
FROM Customers c
WHERE NOT EXISTS (SELECT 1 FROM Orders o WHERE o.customerId = c.id);
