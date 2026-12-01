-- 1789. Primary Department for Each Employee
-- Pattern: OR two conditions: flagged primary, or the only department the employee has.
SELECT employee_id, department_id
FROM Employee
WHERE primary_flag = 'Y'
   OR employee_id IN (
        SELECT employee_id FROM Employee GROUP BY employee_id HAVING COUNT(*) = 1
   );
