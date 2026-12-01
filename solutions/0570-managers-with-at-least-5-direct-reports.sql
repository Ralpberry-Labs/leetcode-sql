-- 570. Managers with at Least 5 Direct Reports
-- Pattern: aggregate first in a subquery, then join back for the names.
SELECT m.name
FROM Employee m
JOIN (
    SELECT managerId
    FROM Employee
    WHERE managerId IS NOT NULL
    GROUP BY managerId
    HAVING COUNT(*) >= 5
) r ON r.managerId = m.id;
