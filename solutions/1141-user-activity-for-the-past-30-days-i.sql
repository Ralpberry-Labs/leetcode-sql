-- 1141. User Activity for the Past 30 Days I
-- Pattern: "30 days ending 2019-07-27" includes the end date, so the window starts 2019-06-28.
SELECT activity_date AS day, COUNT(DISTINCT user_id) AS active_users
FROM Activity
WHERE activity_date BETWEEN '2019-06-28' AND '2019-07-27'
GROUP BY activity_date;
