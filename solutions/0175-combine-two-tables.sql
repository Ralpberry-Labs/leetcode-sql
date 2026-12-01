-- 175. Combine Two Tables
-- Pattern: LEFT JOIN keeps every person even when no address exists.
SELECT p.firstName, p.lastName, a.city, a.state
FROM Person p
LEFT JOIN Address a ON a.personId = p.personId;
