-- 184. Department Highest Salary
-- Pattern: RANK per department keeps every employee tied for the top salary.
SELECT Department, Employee, Salary
FROM (
    SELECT d.name AS Department,
           e.name AS Employee,
           e.salary AS Salary,
           RANK() OVER (PARTITION BY e.departmentId ORDER BY e.salary DESC) AS rnk
    FROM Employee e
    JOIN Department d ON d.id = e.departmentId
) ranked
WHERE rnk = 1;
