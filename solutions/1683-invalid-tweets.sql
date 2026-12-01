-- 1683. Invalid Tweets
-- Pattern: CHAR_LENGTH counts characters; MySQL's LENGTH counts bytes.
SELECT tweet_id
FROM Tweets
WHERE CHAR_LENGTH(content) > 15;
