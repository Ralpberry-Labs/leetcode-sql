-- 626. Exchange Seats
-- Pattern: rewrite the id, then sort. The last odd seat stays put when the count is odd.
SELECT CASE
           WHEN id % 2 = 1 AND id = (SELECT MAX(id) FROM Seat) THEN id
           WHEN id % 2 = 1 THEN id + 1
           ELSE id - 1
       END AS id,
       student
FROM Seat
ORDER BY id;
