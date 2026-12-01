-- 185. Department Top Three Salaries
-- Pattern: DENSE_RANK because "top three unique salaries" ignores how many people share one.
SELECT Department, Employee, Salary
FROM (
    SELECT d.name AS Department,
           e.name AS Employee,
           e.salary AS Salary,
           DENSE_RANK() OVER (PARTITION BY e.departmentId ORDER BY e.salary DESC) AS rnk
    FROM Employee e
    JOIN Department d ON d.id = e.departmentId
) ranked
WHERE rnk <= 3;
