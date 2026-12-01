-- 585. Investments in 2016
-- Pattern: window COUNTs attach group sizes to each row without collapsing it.
SELECT ROUND(SUM(tiv_2016), 2) AS tiv_2016
FROM (
    SELECT tiv_2016,
           COUNT(*) OVER (PARTITION BY tiv_2015) AS same_2015,
           COUNT(*) OVER (PARTITION BY lat, lon) AS same_place
    FROM Insurance
) t
WHERE same_2015 > 1 AND same_place = 1;
