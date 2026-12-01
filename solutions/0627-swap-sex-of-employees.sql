-- 627. Swap Sex of Employees
-- Pattern: a single UPDATE with CASE swaps values without a temporary table.
UPDATE Salary
SET sex = CASE sex WHEN 'm' THEN 'f' ELSE 'm' END;
