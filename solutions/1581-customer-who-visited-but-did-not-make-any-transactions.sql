-- 1581. Customer Who Visited but Did Not Make Any Transactions
-- Pattern: LEFT JOIN ... WHERE right.key IS NULL is the classic anti-join.
SELECT v.customer_id, COUNT(*) AS count_no_trans
FROM Visits v
LEFT JOIN Transactions t ON t.visit_id = v.visit_id
WHERE t.transaction_id IS NULL
GROUP BY v.customer_id;
