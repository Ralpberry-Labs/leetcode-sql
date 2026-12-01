-- 181. Employees Earning More Than Their Managers
-- Pattern: self-join the table to itself, one alias per role.
SELECT e.name AS Employee
FROM Employee e
JOIN Employee m ON m.id = e.managerId
WHERE e.salary > m.salary;
