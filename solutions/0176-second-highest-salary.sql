-- 176. Second Highest Salary
-- Pattern: a scalar subquery returns NULL (not an empty result) when there is no second value.
SELECT (
    SELECT DISTINCT salary
    FROM Employee
    ORDER BY salary DESC
    LIMIT 1 OFFSET 1
) AS SecondHighestSalary;
