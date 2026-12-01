-- 1174. Immediate Food Delivery II
-- Pattern: first row per customer, then AVG(condition) * 100 for a percentage.
SELECT ROUND(AVG(order_date = customer_pref_delivery_date) * 100, 2) AS immediate_percentage
FROM (
    SELECT order_date, customer_pref_delivery_date,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date) AS rn
    FROM Delivery
) firsts
WHERE rn = 1;
