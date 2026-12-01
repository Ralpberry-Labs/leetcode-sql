-- 1934. Confirmation Rate
-- Pattern: LEFT JOIN keeps users with no requests; AVG over only NULLs is NULL, so default it to 0.
SELECT s.user_id,
       ROUND(IFNULL(AVG(c.action = 'confirmed'), 0), 2) AS confirmation_rate
FROM Signups s
LEFT JOIN Confirmations c ON c.user_id = s.user_id
GROUP BY s.user_id;
