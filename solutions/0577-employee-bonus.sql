-- 577. Employee Bonus
-- Pattern: after a LEFT JOIN, missing rows are NULL and NULL < 1000 is not true, so test it explicitly.
SELECT e.name, b.bonus
FROM Employee e
LEFT JOIN Bonus b ON b.empId = e.empId
WHERE b.bonus < 1000 OR b.bonus IS NULL;
