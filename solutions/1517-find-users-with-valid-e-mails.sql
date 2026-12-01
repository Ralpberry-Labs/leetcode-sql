-- 1517. Find Users With Valid E-Mails
-- Pattern: anchored regular expression. The 'c' flag makes MySQL's REGEXP_LIKE case-sensitive,
-- so '@LEETCODE.COM' is rejected.
SELECT user_id, name, mail
FROM Users
WHERE REGEXP_LIKE(mail, '^[A-Za-z][A-Za-z0-9_.-]*@leetcode[.]com$', 'c');
