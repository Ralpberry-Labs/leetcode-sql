-- 1907. Count Salary Categories
-- Pattern: one row per category even when its count is 0, so build each row explicitly.
SELECT 'Low Salary' AS category, COALESCE(SUM(income < 20000), 0) AS accounts_count FROM Accounts
UNION ALL
SELECT 'Average Salary', COALESCE(SUM(income BETWEEN 20000 AND 50000), 0) FROM Accounts
UNION ALL
SELECT 'High Salary', COALESCE(SUM(income > 50000), 0) FROM Accounts;
