-- 550. Game Play Analysis IV
-- Pattern: find each player's first login, then check for a login exactly one day later.
SELECT ROUND(
           COUNT(DISTINCT a.player_id) * 1.0 / (SELECT COUNT(DISTINCT player_id) FROM Activity),
           2) AS fraction
FROM Activity a
JOIN (
    SELECT player_id, MIN(event_date) AS first_login
    FROM Activity
    GROUP BY player_id
) f ON f.player_id = a.player_id
WHERE DATEDIFF(a.event_date, f.first_login) = 1;
