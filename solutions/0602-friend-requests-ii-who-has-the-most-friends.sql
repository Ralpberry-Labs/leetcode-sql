-- 602. Friend Requests II: Who Has the Most Friends
-- Pattern: UNION ALL both columns into one list of (person) so each friendship counts for both people.
SELECT id, COUNT(*) AS num
FROM (
    SELECT requester_id AS id FROM RequestAccepted
    UNION ALL
    SELECT accepter_id AS id FROM RequestAccepted
) people
GROUP BY id
ORDER BY num DESC
LIMIT 1;
