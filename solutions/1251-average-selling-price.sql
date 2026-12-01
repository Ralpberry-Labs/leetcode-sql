-- 1251. Average Selling Price
-- Pattern: join on a date range; LEFT JOIN + IFNULL keeps products that never sold.
SELECT p.product_id,
       IFNULL(ROUND(SUM(p.price * u.units) * 1.0 / SUM(u.units), 2), 0) AS average_price
FROM Prices p
LEFT JOIN UnitsSold u
       ON u.product_id = p.product_id
      AND u.purchase_date BETWEEN p.start_date AND p.end_date
GROUP BY p.product_id;
