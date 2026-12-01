# LeetCode SQL: 60 Classic Problems Solved and Explained by Pattern (Joins, Window Functions, CTEs)

Clear, tested solutions to 60 classic LeetCode SQL problems, in the spirit of the "Top SQL 50" interview set and beyond, grouped by the pattern you need to recognise: joins, NULL logic, GROUP BY and HAVING, conditional aggregation, subqueries, window functions, CTEs, string functions and data modification. It is for anyone preparing for a data analyst, data engineer, analytics engineer or backend SQL interview who wants to understand *why* a query works, not just copy it.

Every solution is written for MySQL 8 (LeetCode's default SQL engine) and is automatically tested on SQLite with small fixtures, so the answers are checked, not guessed.

Last reviewed: December 2026

## Table of Contents

- [How to use this repo](#how-to-use-this-repo)
- [How a SQL query is evaluated](#how-a-sql-query-is-evaluated)
- [Pattern guide](#pattern-guide)
  - [Joins at a glance](#joins-at-a-glance)
  - [NULL and three-valued logic](#null-and-three-valued-logic)
  - [Anti-joins: NOT EXISTS vs NOT IN vs LEFT JOIN](#anti-joins-not-exists-vs-not-in-vs-left-join)
  - [GROUP BY, HAVING and conditional aggregation](#group-by-having-and-conditional-aggregation)
  - [Ratios, percentages and integer division](#ratios-percentages-and-integer-division)
  - [Window functions cheat sheet](#window-functions-cheat-sheet)
  - [Top N per group](#top-n-per-group)
  - [Running totals and moving averages](#running-totals-and-moving-averages)
  - [Gaps and islands](#gaps-and-islands)
  - [CTEs for multi-step logic](#ctes-for-multi-step-logic)
- [SQL dialect differences (MySQL, PostgreSQL, SQLite, SQL Server)](#sql-dialect-differences-mysql-postgresql-sqlite-sql-server)
- [The 60 problems](#the-60-problems)
  - [Filtering and NULL logic](#filtering-and-null-logic)
  - [Joins](#joins)
  - [Aggregation with GROUP BY and HAVING](#aggregation-with-group-by-and-having)
  - [CASE and conditional logic](#case-and-conditional-logic)
  - [Subqueries](#subqueries)
  - [Window functions](#window-functions)
  - [CTEs and multi-step queries](#ctes-and-multi-step-queries)
  - [String functions and regular expressions](#string-functions-and-regular-expressions)
  - [Data modification (UPDATE and DELETE)](#data-modification-update-and-delete)
- [Interview tips for SQL rounds](#interview-tips-for-sql-rounds)
- [Running the tests](#running-the-tests)
- [Common mistakes checklist](#common-mistakes-checklist)
- [Where to practise SQL beyond LeetCode](#where-to-practise-sql-beyond-leetcode)
- [FAQ](#faq)
- [Where to go next](#where-to-go-next)
- [Contributing](#contributing)
- [More free resources](#more-free-resources)

## How to use this repo

1. Pick a pattern section below and read the short guide first.
2. Open the problem on LeetCode, try it for 15 minutes, then compare with the solution here.
3. Read the one-line **Pattern** note above each solution. That line is what transfers to new problems.
4. Re-solve the problems you missed a few days later without looking.

Problems are listed by pattern, not by number, because interviews test patterns. Numbers and titles match LeetCode so you can find each one.

## How a SQL query is evaluated

SQL is written in one order and evaluated in another. Most "why doesn't my alias work?" bugs come from this table.

| Step | Clause | What it can see |
|------|--------|-----------------|
| 1 | `FROM` and `JOIN ... ON` | Raw tables |
| 2 | `WHERE` | Single rows. No aggregates, no SELECT aliases |
| 3 | `GROUP BY` | Rows collapse into groups |
| 4 | `HAVING` | Groups and aggregates such as `COUNT(*)` |
| 5 | Window functions | The grouped result, row by row |
| 6 | `SELECT` | Computes output columns and aliases |
| 7 | `DISTINCT` | Removes duplicate output rows |
| 8 | `ORDER BY` | Can use SELECT aliases |
| 9 | `LIMIT` / `OFFSET` | Trims the final rows |

Consequences:

- You cannot filter on a window function in `WHERE`. Compute it in a subquery or CTE, then filter outside (see #184, #185).
- You cannot use a `SELECT` alias in `WHERE`, but you can in `ORDER BY`. MySQL also allows aliases in `GROUP BY` and `HAVING` as an extension; standard SQL does not.
- `HAVING` without `GROUP BY` treats the whole table as one group.

## Pattern guide

### Joins at a glance

| Join | Keeps | Typical use |
|------|-------|-------------|
| `INNER JOIN` | Only matching pairs | Look up a name for an id (#1068, #181) |
| `LEFT JOIN` | All rows from the left, NULLs where the right is missing | "Include customers with no orders" (#175, #1378) |
| `LEFT JOIN ... WHERE right.id IS NULL` | Left rows with no match | Anti-join (#1581) |
| `CROSS JOIN` | Every combination | Build a full grid before counting (#1280) |
| Self-join | Rows matched to other rows of the same table | Employee vs manager, today vs yesterday (#181, #197) |

The most common join bug: putting a filter on the right table in `WHERE` after a `LEFT JOIN`. It silently turns the join into an inner join, because unmatched rows have NULL there and fail the filter. Put such filters in the `ON` clause instead (#1251, #1280).

### NULL and three-valued logic

Comparisons with NULL are neither true nor false; they are *unknown*, and `WHERE` keeps only true rows.

```sql
-- Wrong: drops customers whose referee_id is NULL
SELECT name FROM Customer WHERE referee_id <> 2;

-- Right
SELECT name FROM Customer WHERE referee_id <> 2 OR referee_id IS NULL;
```

Rules worth memorising:

- `NULL = NULL` is unknown. Use `IS NULL` / `IS NOT NULL`.
- `COUNT(*)` counts rows; `COUNT(column)` skips NULLs. That difference is the trick in #1280 and #1729.
- `SUM`, `AVG`, `MAX` ignore NULLs, and return NULL on an empty input. Wrap with `COALESCE(x, 0)` when the problem wants 0 (#1251, #1934).
- `GROUP BY` puts all NULLs in one group.
- `x NOT IN (subquery)` returns no rows at all if the subquery produces a NULL. See the next section.

### Anti-joins: NOT EXISTS vs NOT IN vs LEFT JOIN

"Find rows in A that have no match in B" has three common spellings:

```sql
-- 1. NOT EXISTS: safest, handles NULLs correctly, usually well optimised
SELECT c.name FROM Customers c
WHERE NOT EXISTS (SELECT 1 FROM Orders o WHERE o.customerId = c.id);

-- 2. LEFT JOIN + IS NULL: same result, often what interviewers expect to see
SELECT c.name FROM Customers c
LEFT JOIN Orders o ON o.customerId = c.id
WHERE o.id IS NULL;

-- 3. NOT IN: correct only if the subquery can never return NULL
SELECT c.name FROM Customers c
WHERE c.id NOT IN (SELECT customerId FROM Orders WHERE customerId IS NOT NULL);
```

### GROUP BY, HAVING and conditional aggregation

`WHERE` filters rows before grouping, `HAVING` filters groups after. Conditional aggregation computes several filtered totals in one pass, which is also how you pivot rows into columns:

```sql
SELECT country,
       COUNT(*)                                              AS all_tx,
       SUM(CASE WHEN state = 'approved' THEN 1 ELSE 0 END)    AS approved_tx,
       SUM(CASE WHEN state = 'approved' THEN amount ELSE 0 END) AS approved_amount
FROM Transactions
GROUP BY country;
```

In MySQL and SQLite a comparison is already 0 or 1, so `SUM(state = 'approved')` works too. PostgreSQL needs `COUNT(*) FILTER (WHERE state = 'approved')` or `SUM((state = 'approved')::int)`.

"Relational division" (customers who bought *every* product) is a `HAVING COUNT(DISTINCT ...) = (SELECT COUNT(*) ...)` check (#1045).

### Ratios, percentages and integer division

- `AVG(condition)` is the shortest way to get "fraction of rows where condition holds" (#262, #1174, #1934).
- In MySQL, `/` always returns a decimal. In PostgreSQL, SQLite and SQL Server, integer / integer truncates (`1 / 3 = 0`). Multiply by `1.0` first to be portable (#550, #1633).
- Round at the very end: `ROUND(x, 2)`. Rounding intermediate values changes answers.

### Window functions cheat sheet

A window function computes a value across related rows *without* collapsing them.

```sql
function(...) OVER (
    PARTITION BY group_columns      -- optional: restart per group
    ORDER BY sort_columns           -- optional: defines "before" and "after"
    ROWS BETWEEN ... AND ...        -- optional: frame for running / moving aggregates
)
```

How the ranking functions treat ties, for scores 100, 90, 90, 80:

| score | ROW_NUMBER | RANK | DENSE_RANK |
|-------|-----------|------|------------|
| 100 | 1 | 1 | 1 |
| 90 | 2 | 2 | 2 |
| 90 | 3 | 2 | 2 |
| 80 | 4 | 4 | 3 |

| Function | Use it for | Problems |
|----------|-----------|----------|
| `ROW_NUMBER()` | Exactly one row per group (latest price, first order) | #1164, #1174 |
| `RANK()` | All ties at the top, gaps after ties | #184, #1070 |
| `DENSE_RANK()` | "Top 3 distinct values" | #178, #185 |
| `LAG(x, n)` / `LEAD(x, n)` | Compare with previous / next rows | #180 |
| `SUM(x) OVER (ORDER BY ...)` | Running total | #1204 |
| `SUM(x) OVER (ORDER BY ... ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` | Moving 7-row sum | #1321 |
| `COUNT(*) OVER (PARTITION BY ...)` | Attach a group size to each row | #585, #601 |

Note: with `ORDER BY` and no explicit frame, the default frame is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, which treats rows with equal sort keys as peers and includes them together. Use `ROWS` when you mean physical rows.

### Top N per group

The template behind #184 and #185:

```sql
SELECT *
FROM (
    SELECT t.*,
           DENSE_RANK() OVER (PARTITION BY group_col ORDER BY value_col DESC) AS rnk
    FROM t
) ranked
WHERE rnk <= 3;
```

Choose `ROW_NUMBER` for exactly N rows, `RANK` to keep ties (may exceed N), and `DENSE_RANK` for the top N *distinct values*.

### Running totals and moving averages

```sql
-- Running total in a fixed order
SUM(weight) OVER (ORDER BY turn)

-- 7-day moving sum, after first aggregating to one row per day
SUM(daily_amount) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)
```

Aggregate to one row per day *first* (#1321). Otherwise "6 preceding rows" counts individual transactions, not days. If days can be missing, join against a calendar table before windowing.

### Gaps and islands

To find runs of consecutive ids (or dates) that meet a condition, filter first, then compute `id - ROW_NUMBER() OVER (ORDER BY id)`. That difference is constant inside each run, so it works as a group key (#601).

```
id:          4  5  6  8  9
row_number:  1  2  3  4  5
id - rn:     3  3  3  4  4   -> two islands: {4,5,6} and {8,9}
```

For dates, use `DATE_SUB(day, INTERVAL rn DAY)` in MySQL or `day - rn * INTERVAL '1 day'` in PostgreSQL.

### CTEs for multi-step logic

A `WITH` clause names an intermediate result so you can build a query in readable steps. Both MySQL 8 and PostgreSQL support CTEs and recursive CTEs.

```sql
WITH daily AS (
    SELECT visited_on, SUM(amount) AS amount FROM Customer GROUP BY visited_on
),
windowed AS (
    SELECT visited_on,
           SUM(amount) OVER (ORDER BY visited_on ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS amount,
           ROW_NUMBER() OVER (ORDER BY visited_on) AS day_number
    FROM daily
)
SELECT * FROM windowed WHERE day_number >= 7;
```

A recursive CTE generates rows, for example a calendar to fill missing days:

```sql
WITH RECURSIVE days AS (
    SELECT DATE '2024-01-01' AS d
    UNION ALL
    SELECT d + INTERVAL 1 DAY FROM days WHERE d < DATE '2024-01-31'
)
SELECT d FROM days;   -- MySQL 8 syntax; PostgreSQL: d + INTERVAL '1 day'
```

## SQL dialect differences (MySQL, PostgreSQL, SQLite, SQL Server)

LeetCode lets you submit SQL in several engines. These are the differences that break solutions most often.

| Task | MySQL 8 | PostgreSQL | SQLite | SQL Server |
|------|---------|------------|--------|------------|
| Days between dates | `DATEDIFF(a, b)` | `a::date - b::date` | `julianday(a) - julianday(b)` | `DATEDIFF(day, b, a)` |
| Add one day | `DATE_ADD(d, INTERVAL 1 DAY)` | `d + INTERVAL '1 day'` | `date(d, '+1 day')` | `DATEADD(day, 1, d)` |
| Year-month string | `DATE_FORMAT(d, '%Y-%m')` | `TO_CHAR(d, 'YYYY-MM')` | `strftime('%Y-%m', d)` | `FORMAT(d, 'yyyy-MM')` |
| String aggregation | `GROUP_CONCAT(x ORDER BY x SEPARATOR ',')` | `STRING_AGG(x, ',' ORDER BY x)` | `group_concat(x, ',')` | `STRING_AGG(x, ',') WITHIN GROUP (ORDER BY x)` |
| Integer / integer | Decimal result | Truncates | Truncates | Truncates |
| Boolean in arithmetic | `SUM(a > b)` works | Needs `CASE` or `::int` | `SUM(a > b)` works | Needs `CASE` |
| First N rows | `LIMIT n` | `LIMIT n` | `LIMIT n` | `TOP n` or `OFFSET 0 ROWS FETCH NEXT n ROWS ONLY` |
| Quote an identifier | `` `rank` `` | `"rank"` | `"rank"` or `` `rank` `` | `[rank]` |
| Character length | `CHAR_LENGTH(s)` (`LENGTH` is bytes) | `LENGTH(s)` | `length(s)` | `LEN(s)` (ignores trailing spaces) |
| Case-sensitive regex | `REGEXP_LIKE(s, p, 'c')` | `s ~ p` | Needs an extension or user function | Depends on version; check your server |

## The 60 problems

Each solution file lives in [`solutions/`](solutions/) and is named `<number>-<slug>.sql`. Difficulty labels are LeetCode's.

### Filtering and NULL logic

#### 1757. Recyclable and Low Fat Products

[Problem on LeetCode](https://leetcode.com/problems/recyclable-and-low-fat-products/) · Easy · [`1757-recyclable-and-low-fat-products.sql`](solutions/1757-recyclable-and-low-fat-products.sql)

```sql
SELECT product_id
FROM Products
WHERE low_fats = 'Y' AND recyclable = 'Y';
```

#### 584. Find Customer Referee

[Problem on LeetCode](https://leetcode.com/problems/find-customer-referee/) · Easy · [`0584-find-customer-referee.sql`](solutions/0584-find-customer-referee.sql)

Pattern: three-valued logic. NULL <> 2 is NULL (not true), so NULL rows need their own test.

```sql
SELECT name
FROM Customer
WHERE referee_id <> 2 OR referee_id IS NULL;
```

#### 595. Big Countries

[Problem on LeetCode](https://leetcode.com/problems/big-countries/) · Easy · [`0595-big-countries.sql`](solutions/0595-big-countries.sql)

```sql
SELECT name, population, area
FROM World
WHERE area >= 3000000 OR population >= 25000000;
```

#### 1148. Article Views I

[Problem on LeetCode](https://leetcode.com/problems/article-views-i/) · Easy · [`1148-article-views-i.sql`](solutions/1148-article-views-i.sql)

```sql
SELECT DISTINCT author_id AS id
FROM Views
WHERE author_id = viewer_id
ORDER BY id;
```

#### 1683. Invalid Tweets

[Problem on LeetCode](https://leetcode.com/problems/invalid-tweets/) · Easy · [`1683-invalid-tweets.sql`](solutions/1683-invalid-tweets.sql)

Pattern: CHAR_LENGTH counts characters; MySQL's LENGTH counts bytes.

```sql
SELECT tweet_id
FROM Tweets
WHERE CHAR_LENGTH(content) > 15;
```

#### 620. Not Boring Movies

[Problem on LeetCode](https://leetcode.com/problems/not-boring-movies/) · Easy · [`0620-not-boring-movies.sql`](solutions/0620-not-boring-movies.sql)

Pattern: id % 2 works in MySQL, PostgreSQL and SQLite (MOD() is not available everywhere).

```sql
SELECT id, movie, description, rating
FROM Cinema
WHERE id % 2 = 1 AND description <> 'boring'
ORDER BY rating DESC;
```

### Joins

#### 175. Combine Two Tables

[Problem on LeetCode](https://leetcode.com/problems/combine-two-tables/) · Easy · [`0175-combine-two-tables.sql`](solutions/0175-combine-two-tables.sql)

Pattern: LEFT JOIN keeps every person even when no address exists.

```sql
SELECT p.firstName, p.lastName, a.city, a.state
FROM Person p
LEFT JOIN Address a ON a.personId = p.personId;
```

#### 181. Employees Earning More Than Their Managers

[Problem on LeetCode](https://leetcode.com/problems/employees-earning-more-than-their-managers/) · Easy · [`0181-employees-earning-more-than-their-managers.sql`](solutions/0181-employees-earning-more-than-their-managers.sql)

Pattern: self-join the table to itself, one alias per role.

```sql
SELECT e.name AS Employee
FROM Employee e
JOIN Employee m ON m.id = e.managerId
WHERE e.salary > m.salary;
```

#### 183. Customers Who Never Order

[Problem on LeetCode](https://leetcode.com/problems/customers-who-never-order/) · Easy · [`0183-customers-who-never-order.sql`](solutions/0183-customers-who-never-order.sql)

Pattern: anti-join. NOT EXISTS is safe even if Orders.customerId contained NULLs (NOT IN is not).

```sql
SELECT c.name AS Customers
FROM Customers c
WHERE NOT EXISTS (SELECT 1 FROM Orders o WHERE o.customerId = c.id);
```

#### 1378. Replace Employee ID With The Unique Identifier

[Problem on LeetCode](https://leetcode.com/problems/replace-employee-id-with-the-unique-identifier/) · Easy · [`1378-replace-employee-id-with-the-unique-identifier.sql`](solutions/1378-replace-employee-id-with-the-unique-identifier.sql)

```sql
SELECT u.unique_id, e.name
FROM Employees e
LEFT JOIN EmployeeUNI u ON u.id = e.id;
```

#### 1068. Product Sales Analysis I

[Problem on LeetCode](https://leetcode.com/problems/product-sales-analysis-i/) · Easy · [`1068-product-sales-analysis-i.sql`](solutions/1068-product-sales-analysis-i.sql)

```sql
SELECT p.product_name, s.year, s.price
FROM Sales s
JOIN Product p ON p.product_id = s.product_id;
```

#### 1581. Customer Who Visited but Did Not Make Any Transactions

[Problem on LeetCode](https://leetcode.com/problems/customer-who-visited-but-did-not-make-any-transactions/) · Easy · [`1581-customer-who-visited-but-did-not-make-any-transactions.sql`](solutions/1581-customer-who-visited-but-did-not-make-any-transactions.sql)

Pattern: LEFT JOIN ... WHERE right.key IS NULL is the classic anti-join.

```sql
SELECT v.customer_id, COUNT(*) AS count_no_trans
FROM Visits v
LEFT JOIN Transactions t ON t.visit_id = v.visit_id
WHERE t.transaction_id IS NULL
GROUP BY v.customer_id;
```

#### 197. Rising Temperature

[Problem on LeetCode](https://leetcode.com/problems/rising-temperature/) · Easy · [`0197-rising-temperature.sql`](solutions/0197-rising-temperature.sql)

Pattern: self-join on "yesterday". Compare dates with DATEDIFF, never with id - 1.

```sql
SELECT today.id
FROM Weather today
JOIN Weather yesterday ON DATEDIFF(today.recordDate, yesterday.recordDate) = 1
WHERE today.temperature > yesterday.temperature;
```

#### 1661. Average Time of Process per Machine

[Problem on LeetCode](https://leetcode.com/problems/average-time-of-process-per-machine/) · Easy · [`1661-average-time-of-process-per-machine.sql`](solutions/1661-average-time-of-process-per-machine.sql)

Pattern: self-join the 'start' row to its matching 'end' row.

```sql
SELECT s.machine_id,
       ROUND(AVG(e.timestamp - s.timestamp), 3) AS processing_time
FROM Activity s
JOIN Activity e
  ON e.machine_id = s.machine_id
 AND e.process_id = s.process_id
 AND e.activity_type = 'end'
WHERE s.activity_type = 'start'
GROUP BY s.machine_id;
```

#### 577. Employee Bonus

[Problem on LeetCode](https://leetcode.com/problems/employee-bonus/) · Easy · [`0577-employee-bonus.sql`](solutions/0577-employee-bonus.sql)

Pattern: after a LEFT JOIN, missing rows are NULL and NULL < 1000 is not true, so test it explicitly.

```sql
SELECT e.name, b.bonus
FROM Employee e
LEFT JOIN Bonus b ON b.empId = e.empId
WHERE b.bonus < 1000 OR b.bonus IS NULL;
```

#### 1280. Students and Examinations

[Problem on LeetCode](https://leetcode.com/problems/students-and-examinations/) · Easy · [`1280-students-and-examinations.sql`](solutions/1280-students-and-examinations.sql)

Pattern: CROSS JOIN builds every (student, subject) pair; LEFT JOIN counts attendance, including zero.

```sql
SELECT s.student_id, s.student_name, sub.subject_name,
       COUNT(e.student_id) AS attended_exams
FROM Students s
CROSS JOIN Subjects sub
LEFT JOIN Examinations e
       ON e.student_id = s.student_id AND e.subject_name = sub.subject_name
GROUP BY s.student_id, s.student_name, sub.subject_name
ORDER BY s.student_id, sub.subject_name;
```

#### 570. Managers with at Least 5 Direct Reports

[Problem on LeetCode](https://leetcode.com/problems/managers-with-at-least-5-direct-reports/) · Medium · [`0570-managers-with-at-least-5-direct-reports.sql`](solutions/0570-managers-with-at-least-5-direct-reports.sql)

Pattern: aggregate first in a subquery, then join back for the names.

```sql
SELECT m.name
FROM Employee m
JOIN (
    SELECT managerId
    FROM Employee
    WHERE managerId IS NOT NULL
    GROUP BY managerId
    HAVING COUNT(*) >= 5
) r ON r.managerId = m.id;
```

#### 1934. Confirmation Rate

[Problem on LeetCode](https://leetcode.com/problems/confirmation-rate/) · Medium · [`1934-confirmation-rate.sql`](solutions/1934-confirmation-rate.sql)

Pattern: LEFT JOIN keeps users with no requests; AVG over only NULLs is NULL, so default it to 0.

```sql
SELECT s.user_id,
       ROUND(IFNULL(AVG(c.action = 'confirmed'), 0), 2) AS confirmation_rate
FROM Signups s
LEFT JOIN Confirmations c ON c.user_id = s.user_id
GROUP BY s.user_id;
```

### Aggregation with GROUP BY and HAVING

#### 182. Duplicate Emails

[Problem on LeetCode](https://leetcode.com/problems/duplicate-emails/) · Easy · [`0182-duplicate-emails.sql`](solutions/0182-duplicate-emails.sql)

Pattern: GROUP BY + HAVING filters groups, WHERE filters rows.

```sql
SELECT email AS Email
FROM Person
GROUP BY email
HAVING COUNT(*) > 1;
```

#### 2356. Number of Unique Subjects Taught by Each Teacher

[Problem on LeetCode](https://leetcode.com/problems/number-of-unique-subjects-taught-by-each-teacher/) · Easy · [`2356-number-of-unique-subjects-taught-by-each-teacher.sql`](solutions/2356-number-of-unique-subjects-taught-by-each-teacher.sql)

```sql
SELECT teacher_id, COUNT(DISTINCT subject_id) AS cnt
FROM Teacher
GROUP BY teacher_id;
```

#### 1729. Find Followers Count

[Problem on LeetCode](https://leetcode.com/problems/find-followers-count/) · Easy · [`1729-find-followers-count.sql`](solutions/1729-find-followers-count.sql)

```sql
SELECT user_id, COUNT(follower_id) AS followers_count
FROM Followers
GROUP BY user_id
ORDER BY user_id;
```

#### 596. Classes With at Least 5 Students

[Problem on LeetCode](https://leetcode.com/problems/classes-with-at-least-5-students/) · Easy · [`0596-classes-with-at-least-5-students.sql`](solutions/0596-classes-with-at-least-5-students.sql)

```sql
SELECT class
FROM Courses
GROUP BY class
HAVING COUNT(student) >= 5;
```

#### 619. Biggest Single Number

[Problem on LeetCode](https://leetcode.com/problems/biggest-single-number/) · Easy · [`0619-biggest-single-number.sql`](solutions/0619-biggest-single-number.sql)

Pattern: MAX over an empty set returns NULL, which is exactly the required output.

```sql
SELECT MAX(num) AS num
FROM (
    SELECT num FROM MyNumbers GROUP BY num HAVING COUNT(*) = 1
) singles;
```

#### 1045. Customers Who Bought All Products

[Problem on LeetCode](https://leetcode.com/problems/customers-who-bought-all-products/) · Medium · [`1045-customers-who-bought-all-products.sql`](solutions/1045-customers-who-bought-all-products.sql)

Pattern: relational division. Count distinct products per customer and compare to the total.

```sql
SELECT customer_id
FROM Customer
GROUP BY customer_id
HAVING COUNT(DISTINCT product_key) = (SELECT COUNT(*) FROM Product);
```

#### 1141. User Activity for the Past 30 Days I

[Problem on LeetCode](https://leetcode.com/problems/user-activity-for-the-past-30-days-i/) · Easy · [`1141-user-activity-for-the-past-30-days-i.sql`](solutions/1141-user-activity-for-the-past-30-days-i.sql)

Pattern: "30 days ending 2019-07-27" includes the end date, so the window starts 2019-06-28.

```sql
SELECT activity_date AS day, COUNT(DISTINCT user_id) AS active_users
FROM Activity
WHERE activity_date BETWEEN '2019-06-28' AND '2019-07-27'
GROUP BY activity_date;
```

#### 1075. Project Employees I

[Problem on LeetCode](https://leetcode.com/problems/project-employees-i/) · Easy · [`1075-project-employees-i.sql`](solutions/1075-project-employees-i.sql)

```sql
SELECT p.project_id, ROUND(AVG(e.experience_years), 2) AS average_years
FROM Project p
JOIN Employee e ON e.employee_id = p.employee_id
GROUP BY p.project_id;
```

#### 1251. Average Selling Price

[Problem on LeetCode](https://leetcode.com/problems/average-selling-price/) · Easy · [`1251-average-selling-price.sql`](solutions/1251-average-selling-price.sql)

Pattern: join on a date range; LEFT JOIN + IFNULL keeps products that never sold.

```sql
SELECT p.product_id,
       IFNULL(ROUND(SUM(p.price * u.units) * 1.0 / SUM(u.units), 2), 0) AS average_price
FROM Prices p
LEFT JOIN UnitsSold u
       ON u.product_id = p.product_id
      AND u.purchase_date BETWEEN p.start_date AND p.end_date
GROUP BY p.product_id;
```

#### 1633. Percentage of Users Attended a Contest

[Problem on LeetCode](https://leetcode.com/problems/percentage-of-users-attended-a-contest/) · Easy · [`1633-percentage-of-users-attended-a-contest.sql`](solutions/1633-percentage-of-users-attended-a-contest.sql)

```sql
SELECT contest_id,
       ROUND(COUNT(DISTINCT user_id) * 100.0 / (SELECT COUNT(*) FROM Users), 2) AS percentage
FROM Register
GROUP BY contest_id
ORDER BY percentage DESC, contest_id;
```

#### 1211. Queries Quality and Percentage

[Problem on LeetCode](https://leetcode.com/problems/queries-quality-and-percentage/) · Easy · [`1211-queries-quality-and-percentage.sql`](solutions/1211-queries-quality-and-percentage.sql)

Pattern: multiply by 1.0 so integer division never truncates (SQLite and SQL Server do integer division).

```sql
SELECT query_name,
       ROUND(AVG(rating * 1.0 / position), 2) AS quality,
       ROUND(AVG(rating < 3) * 100, 2) AS poor_query_percentage
FROM Queries
WHERE query_name IS NOT NULL
GROUP BY query_name;
```

#### 1193. Monthly Transactions I

[Problem on LeetCode](https://leetcode.com/problems/monthly-transactions-i/) · Medium · [`1193-monthly-transactions-i.sql`](solutions/1193-monthly-transactions-i.sql)

Pattern: conditional aggregation computes several filtered totals in one pass.

```sql
SELECT DATE_FORMAT(trans_date, '%Y-%m') AS month,
       country,
       COUNT(*) AS trans_count,
       SUM(CASE WHEN state = 'approved' THEN 1 ELSE 0 END) AS approved_count,
       SUM(amount) AS trans_total_amount,
       SUM(CASE WHEN state = 'approved' THEN amount ELSE 0 END) AS approved_total_amount
FROM Transactions
GROUP BY DATE_FORMAT(trans_date, '%Y-%m'), country;
```

#### 550. Game Play Analysis IV

[Problem on LeetCode](https://leetcode.com/problems/game-play-analysis-iv/) · Medium · [`0550-game-play-analysis-iv.sql`](solutions/0550-game-play-analysis-iv.sql)

Pattern: find each player's first login, then check for a login exactly one day later.

```sql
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
```

#### 1327. List the Products Ordered in a Period

[Problem on LeetCode](https://leetcode.com/problems/list-the-products-ordered-in-a-period/) · Easy · [`1327-list-the-products-ordered-in-a-period.sql`](solutions/1327-list-the-products-ordered-in-a-period.sql)

```sql
SELECT p.product_name, SUM(o.unit) AS unit
FROM Orders o
JOIN Products p ON p.product_id = o.product_id
WHERE o.order_date BETWEEN '2020-02-01' AND '2020-02-29'
GROUP BY p.product_id, p.product_name
HAVING SUM(o.unit) >= 100;
```

#### 1731. The Number of Employees Which Report to Each Employee

[Problem on LeetCode](https://leetcode.com/problems/the-number-of-employees-which-report-to-each-employee/) · Easy · [`1731-the-number-of-employees-which-report-to-each-employee.sql`](solutions/1731-the-number-of-employees-which-report-to-each-employee.sql)

```sql
SELECT m.employee_id, m.name,
       COUNT(e.employee_id) AS reports_count,
       ROUND(AVG(e.age)) AS average_age
FROM Employees m
JOIN Employees e ON e.reports_to = m.employee_id
GROUP BY m.employee_id, m.name
ORDER BY m.employee_id;
```

### CASE and conditional logic

#### 610. Triangle Judgement

[Problem on LeetCode](https://leetcode.com/problems/triangle-judgement/) · Easy · [`0610-triangle-judgement.sql`](solutions/0610-triangle-judgement.sql)

```sql
SELECT x, y, z,
       CASE WHEN x + y > z AND x + z > y AND y + z > x THEN 'Yes' ELSE 'No' END AS triangle
FROM Triangle;
```

#### 608. Tree Node

[Problem on LeetCode](https://leetcode.com/problems/tree-node/) · Medium · [`0608-tree-node.sql`](solutions/0608-tree-node.sql)

Pattern: CASE with a subquery. Filter NULLs out of the IN list to stay safe.

```sql
SELECT id,
       CASE
           WHEN p_id IS NULL THEN 'Root'
           WHEN id IN (SELECT p_id FROM Tree WHERE p_id IS NOT NULL) THEN 'Inner'
           ELSE 'Leaf'
       END AS type
FROM Tree;
```

#### 626. Exchange Seats

[Problem on LeetCode](https://leetcode.com/problems/exchange-seats/) · Medium · [`0626-exchange-seats.sql`](solutions/0626-exchange-seats.sql)

Pattern: rewrite the id, then sort. The last odd seat stays put when the count is odd.

```sql
SELECT CASE
           WHEN id % 2 = 1 AND id = (SELECT MAX(id) FROM Seat) THEN id
           WHEN id % 2 = 1 THEN id + 1
           ELSE id - 1
       END AS id,
       student
FROM Seat
ORDER BY id;
```

#### 1789. Primary Department for Each Employee

[Problem on LeetCode](https://leetcode.com/problems/primary-department-for-each-employee/) · Easy · [`1789-primary-department-for-each-employee.sql`](solutions/1789-primary-department-for-each-employee.sql)

Pattern: OR two conditions: flagged primary, or the only department the employee has.

```sql
SELECT employee_id, department_id
FROM Employee
WHERE primary_flag = 'Y'
   OR employee_id IN (
        SELECT employee_id FROM Employee GROUP BY employee_id HAVING COUNT(*) = 1
   );
```

#### 1907. Count Salary Categories

[Problem on LeetCode](https://leetcode.com/problems/count-salary-categories/) · Medium · [`1907-count-salary-categories.sql`](solutions/1907-count-salary-categories.sql)

Pattern: one row per category even when its count is 0, so build each row explicitly.

```sql
SELECT 'Low Salary' AS category, COALESCE(SUM(income < 20000), 0) AS accounts_count FROM Accounts
UNION ALL
SELECT 'Average Salary', COALESCE(SUM(income BETWEEN 20000 AND 50000), 0) FROM Accounts
UNION ALL
SELECT 'High Salary', COALESCE(SUM(income > 50000), 0) FROM Accounts;
```

### Subqueries

#### 176. Second Highest Salary

[Problem on LeetCode](https://leetcode.com/problems/second-highest-salary/) · Medium · [`0176-second-highest-salary.sql`](solutions/0176-second-highest-salary.sql)

Pattern: a scalar subquery returns NULL (not an empty result) when there is no second value.

```sql
SELECT (
    SELECT DISTINCT salary
    FROM Employee
    ORDER BY salary DESC
    LIMIT 1 OFFSET 1
) AS SecondHighestSalary;
```

#### 1978. Employees Whose Manager Left the Company

[Problem on LeetCode](https://leetcode.com/problems/employees-whose-manager-left-the-company/) · Easy · [`1978-employees-whose-manager-left-the-company.sql`](solutions/1978-employees-whose-manager-left-the-company.sql)

```sql
SELECT employee_id
FROM Employees
WHERE salary < 30000
  AND manager_id IS NOT NULL
  AND manager_id NOT IN (SELECT employee_id FROM Employees)
ORDER BY employee_id;
```

### Window functions

#### 178. Rank Scores

[Problem on LeetCode](https://leetcode.com/problems/rank-scores/) · Medium · [`0178-rank-scores.sql`](solutions/0178-rank-scores.sql)

Pattern: DENSE_RANK leaves no gaps after ties. `rank` is a reserved word in MySQL 8, so quote it.

```sql
SELECT score,
       DENSE_RANK() OVER (ORDER BY score DESC) AS `rank`
FROM Scores
ORDER BY score DESC;
```

#### 180. Consecutive Numbers

[Problem on LeetCode](https://leetcode.com/problems/consecutive-numbers/) · Medium · [`0180-consecutive-numbers.sql`](solutions/0180-consecutive-numbers.sql)

Pattern: LAG looks at the previous rows by id; three equal values in a row qualify.

```sql
SELECT DISTINCT num AS ConsecutiveNums
FROM (
    SELECT num,
           LAG(num, 1) OVER (ORDER BY id) AS prev1,
           LAG(num, 2) OVER (ORDER BY id) AS prev2
    FROM Logs
) t
WHERE num = prev1 AND num = prev2;
```

#### 184. Department Highest Salary

[Problem on LeetCode](https://leetcode.com/problems/department-highest-salary/) · Medium · [`0184-department-highest-salary.sql`](solutions/0184-department-highest-salary.sql)

Pattern: RANK per department keeps every employee tied for the top salary.

```sql
SELECT Department, Employee, Salary
FROM (
    SELECT d.name AS Department,
           e.name AS Employee,
           e.salary AS Salary,
           RANK() OVER (PARTITION BY e.departmentId ORDER BY e.salary DESC) AS rnk
    FROM Employee e
    JOIN Department d ON d.id = e.departmentId
) ranked
WHERE rnk = 1;
```

#### 185. Department Top Three Salaries

[Problem on LeetCode](https://leetcode.com/problems/department-top-three-salaries/) · Hard · [`0185-department-top-three-salaries.sql`](solutions/0185-department-top-three-salaries.sql)

Pattern: DENSE_RANK because "top three unique salaries" ignores how many people share one.

```sql
SELECT Department, Employee, Salary
FROM (
    SELECT d.name AS Department,
           e.name AS Employee,
           e.salary AS Salary,
           DENSE_RANK() OVER (PARTITION BY e.departmentId ORDER BY e.salary DESC) AS rnk
    FROM Employee e
    JOIN Department d ON d.id = e.departmentId
) ranked
WHERE rnk <= 3;
```

#### 1070. Product Sales Analysis III

[Problem on LeetCode](https://leetcode.com/problems/product-sales-analysis-iii/) · Medium · [`1070-product-sales-analysis-iii.sql`](solutions/1070-product-sales-analysis-iii.sql)

Pattern: RANK by year inside each product keeps every sale in the first year.

```sql
SELECT product_id, year AS first_year, quantity, price
FROM (
    SELECT product_id, year, quantity, price,
           RANK() OVER (PARTITION BY product_id ORDER BY year) AS rnk
    FROM Sales
) t
WHERE rnk = 1;
```

#### 1164. Product Price at a Given Date

[Problem on LeetCode](https://leetcode.com/problems/product-price-at-a-given-date/) · Medium · [`1164-product-price-at-a-given-date.sql`](solutions/1164-product-price-at-a-given-date.sql)

Pattern: latest row per group with ROW_NUMBER, then LEFT JOIN so products with no change get the default 10.

```sql
WITH latest AS (
    SELECT product_id, new_price,
           ROW_NUMBER() OVER (PARTITION BY product_id ORDER BY change_date DESC) AS rn
    FROM Products
    WHERE change_date <= '2019-08-16'
)
SELECT p.product_id, COALESCE(l.new_price, 10) AS price
FROM (SELECT DISTINCT product_id FROM Products) p
LEFT JOIN latest l ON l.product_id = p.product_id AND l.rn = 1;
```

#### 1174. Immediate Food Delivery II

[Problem on LeetCode](https://leetcode.com/problems/immediate-food-delivery-ii/) · Medium · [`1174-immediate-food-delivery-ii.sql`](solutions/1174-immediate-food-delivery-ii.sql)

Pattern: first row per customer, then AVG(condition) * 100 for a percentage.

```sql
SELECT ROUND(AVG(order_date = customer_pref_delivery_date) * 100, 2) AS immediate_percentage
FROM (
    SELECT order_date, customer_pref_delivery_date,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date) AS rn
    FROM Delivery
) firsts
WHERE rn = 1;
```

#### 1204. Last Person to Fit in the Bus

[Problem on LeetCode](https://leetcode.com/problems/last-person-to-fit-in-the-bus/) · Medium · [`1204-last-person-to-fit-in-the-bus.sql`](solutions/1204-last-person-to-fit-in-the-bus.sql)

Pattern: running total with SUM() OVER (ORDER BY ...).

```sql
SELECT person_name
FROM (
    SELECT person_name, turn,
           SUM(weight) OVER (ORDER BY turn) AS total_weight
    FROM Queue
) t
WHERE total_weight <= 1000
ORDER BY turn DESC
LIMIT 1;
```

#### 585. Investments in 2016

[Problem on LeetCode](https://leetcode.com/problems/investments-in-2016/) · Medium · [`0585-investments-in-2016.sql`](solutions/0585-investments-in-2016.sql)

Pattern: window COUNTs attach group sizes to each row without collapsing it.

```sql
SELECT ROUND(SUM(tiv_2016), 2) AS tiv_2016
FROM (
    SELECT tiv_2016,
           COUNT(*) OVER (PARTITION BY tiv_2015) AS same_2015,
           COUNT(*) OVER (PARTITION BY lat, lon) AS same_place
    FROM Insurance
) t
WHERE same_2015 > 1 AND same_place = 1;
```

#### 1321. Restaurant Growth

[Problem on LeetCode](https://leetcode.com/problems/restaurant-growth/) · Medium · [`1321-restaurant-growth.sql`](solutions/1321-restaurant-growth.sql)

Pattern: aggregate per day first, then a 7-row moving window. Skip the first 6 days.

```sql
WITH daily AS (
    SELECT visited_on, SUM(amount) AS amount
    FROM Customer
    GROUP BY visited_on
),
windowed AS (
    SELECT visited_on,
           SUM(amount) OVER (ORDER BY visited_on ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS amount,
           ROW_NUMBER() OVER (ORDER BY visited_on) AS day_number
    FROM daily
)
SELECT visited_on, amount, ROUND(amount / 7.0, 2) AS average_amount
FROM windowed
WHERE day_number >= 7
ORDER BY visited_on;
```

### CTEs and multi-step queries

#### 601. Human Traffic of Stadium

[Problem on LeetCode](https://leetcode.com/problems/human-traffic-of-stadium/) · Hard · [`0601-human-traffic-of-stadium.sql`](solutions/0601-human-traffic-of-stadium.sql)

Pattern: gaps and islands. id - ROW_NUMBER() is constant inside a run of consecutive ids.

```sql
WITH busy AS (
    SELECT id, visit_date, people,
           id - ROW_NUMBER() OVER (ORDER BY id) AS grp
    FROM Stadium
    WHERE people >= 100
),
runs AS (
    SELECT id, visit_date, people,
           COUNT(*) OVER (PARTITION BY grp) AS run_length
    FROM busy
)
SELECT id, visit_date, people
FROM runs
WHERE run_length >= 3
ORDER BY visit_date;
```

#### 262. Trips and Users

[Problem on LeetCode](https://leetcode.com/problems/trips-and-users/) · Hard · [`0262-trips-and-users.sql`](solutions/0262-trips-and-users.sql)

Pattern: filter both sides of the join, then AVG(condition) gives a ratio directly.

```sql
SELECT t.request_at AS Day,
       ROUND(AVG(t.status <> 'completed'), 2) AS `Cancellation Rate`
FROM Trips t
JOIN Users c ON c.users_id = t.client_id AND c.banned = 'No'
JOIN Users d ON d.users_id = t.driver_id AND d.banned = 'No'
WHERE t.request_at BETWEEN '2013-10-01' AND '2013-10-03'
GROUP BY t.request_at;
```

#### 602. Friend Requests II: Who Has the Most Friends

[Problem on LeetCode](https://leetcode.com/problems/friend-requests-ii-who-has-the-most-friends/) · Medium · [`0602-friend-requests-ii-who-has-the-most-friends.sql`](solutions/0602-friend-requests-ii-who-has-the-most-friends.sql)

Pattern: UNION ALL both columns into one list of (person) so each friendship counts for both people.

```sql
SELECT id, COUNT(*) AS num
FROM (
    SELECT requester_id AS id FROM RequestAccepted
    UNION ALL
    SELECT accepter_id AS id FROM RequestAccepted
) people
GROUP BY id
ORDER BY num DESC
LIMIT 1;
```

#### 1341. Movie Rating

[Problem on LeetCode](https://leetcode.com/problems/movie-rating/) · Medium · [`1341-movie-rating.sql`](solutions/1341-movie-rating.sql)

Pattern: two ranked lookups glued with UNION ALL (not UNION: a user name can equal a movie title).

```sql
SELECT results FROM (
    SELECT u.name AS results
    FROM MovieRating r
    JOIN Users u ON u.user_id = r.user_id
    GROUP BY u.user_id, u.name
    ORDER BY COUNT(*) DESC, u.name
    LIMIT 1
) top_user
UNION ALL
SELECT results FROM (
    SELECT m.title AS results
    FROM MovieRating r
    JOIN Movies m ON m.movie_id = r.movie_id
    WHERE r.created_at BETWEEN '2020-02-01' AND '2020-02-29'
    GROUP BY m.movie_id, m.title
    ORDER BY AVG(r.rating) DESC, m.title
    LIMIT 1
) top_movie;
```

### String functions and regular expressions

#### 1667. Fix Names in a Table

[Problem on LeetCode](https://leetcode.com/problems/fix-names-in-a-table/) · Easy · [`1667-fix-names-in-a-table.sql`](solutions/1667-fix-names-in-a-table.sql)

```sql
SELECT user_id,
       CONCAT(UPPER(SUBSTRING(name, 1, 1)), LOWER(SUBSTRING(name, 2))) AS name
FROM Users
ORDER BY user_id;
```

#### 1527. Patients With a Condition

[Problem on LeetCode](https://leetcode.com/problems/patients-with-a-condition/) · Easy · [`1527-patients-with-a-condition.sql`](solutions/1527-patients-with-a-condition.sql)

Pattern: match a code at the start of the string or at the start of any later word.

```sql
SELECT patient_id, patient_name, conditions
FROM Patients
WHERE conditions LIKE 'DIAB1%' OR conditions LIKE '% DIAB1%';
```

#### 1484. Group Sold Products By The Date

[Problem on LeetCode](https://leetcode.com/problems/group-sold-products-by-the-date/) · Easy · [`1484-group-sold-products-by-the-date.sql`](solutions/1484-group-sold-products-by-the-date.sql)

Pattern: string aggregation. MySQL: GROUP_CONCAT(... SEPARATOR ','), PostgreSQL: STRING_AGG(DISTINCT product, ',' ORDER BY product).

```sql
SELECT sell_date,
       COUNT(DISTINCT product) AS num_sold,
       GROUP_CONCAT(DISTINCT product ORDER BY product SEPARATOR ',') AS products
FROM Activities
GROUP BY sell_date
ORDER BY sell_date;
```

#### 1517. Find Users With Valid E-Mails

[Problem on LeetCode](https://leetcode.com/problems/find-users-with-valid-e-mails/) · Easy · [`1517-find-users-with-valid-e-mails.sql`](solutions/1517-find-users-with-valid-e-mails.sql)

Pattern: anchored regular expression. The 'c' flag makes MySQL's REGEXP_LIKE case-sensitive, so '@LEETCODE.COM' is rejected.

```sql
SELECT user_id, name, mail
FROM Users
WHERE REGEXP_LIKE(mail, '^[A-Za-z][A-Za-z0-9_.-]*@leetcode[.]com$', 'c');
```

### Data modification (UPDATE and DELETE)

#### 627. Swap Sex of Employees

[Problem on LeetCode](https://leetcode.com/problems/swap-sex-of-employees/) · Easy · [`0627-swap-sex-of-employees.sql`](solutions/0627-swap-sex-of-employees.sql)

Pattern: a single UPDATE with CASE swaps values without a temporary table.

```sql
UPDATE Salary
SET sex = CASE sex WHEN 'm' THEN 'f' ELSE 'm' END;
```

#### 196. Delete Duplicate Emails

[Problem on LeetCode](https://leetcode.com/problems/delete-duplicate-emails/) · Easy · [`0196-delete-duplicate-emails.sql`](solutions/0196-delete-duplicate-emails.sql)

Pattern: keep MIN(id) per email. MySQL refuses to read the table it deletes from, so the subquery is wrapped in a derived table (this also runs on PostgreSQL and SQLite).

```sql
DELETE FROM Person
WHERE id NOT IN (
    SELECT keep_id FROM (
        SELECT MIN(id) AS keep_id FROM Person GROUP BY email
    ) AS keepers
);
```

## Interview tips for SQL rounds

- **Ask about duplicates and NULLs first.** "Can a customer have two rows on the same date?" changes the query.
- **Say the grain out loud.** "After this CTE I have one row per user per day." Most wrong answers mix grains.
- **Build in steps.** Start with a `SELECT *` on the join, check row counts, then aggregate.
- **Prefer readable CTEs** over nested subqueries in interviews; correctness and clarity matter more than brevity.
- **Check edge cases:** empty tables, ties, a group with one row, a date at the boundary of a `BETWEEN` range (it is inclusive on both ends).
- **Know one ranking function cold** and be able to explain when the others differ.
- **Watch out for timestamps** in `BETWEEN '2020-02-01' AND '2020-02-29'`: if the column is a `DATETIME`, rows later on Feb 29 are excluded. Use `>= '2020-02-01' AND < '2020-03-01'` for timestamp columns.

## Running the tests

Requirements: Python 3.9+ with an SQLite library of version 3.44 or newer (needed for `concat()` and `ORDER BY` inside aggregates). Check yours with `python3 -c "import sqlite3; print(sqlite3.sqlite_version)"`.

```bash
git clone https://github.com/Ralpberry-Labs/leetcode-sql.git
cd leetcode-sql
python3 tests/run_tests.py
```

The runner loads each `.sql` file, builds the tables from [`tests/cases.py`](tests/cases.py) in an in-memory SQLite database, and compares the output with the expected rows. It registers SQLite versions of the MySQL functions `DATEDIFF`, `DATE_FORMAT`, `CHAR_LENGTH` and `REGEXP_LIKE`, so the files stay exactly as you would submit them on LeetCode with MySQL selected. The fixtures are small hand-made datasets, not copies of LeetCode's test data, so also submit on LeetCode to be sure.

## Common mistakes checklist

Run through this list before you submit any SQL answer:

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Rows with NULL disappear | `col <> x` or `col = x` on a nullable column | Add `OR col IS NULL`, or use `COALESCE` |
| Rows missing after a LEFT JOIN | Right-table filter in `WHERE` | Move the filter into the `ON` clause |
| Counts too high after joins | Joining two one-to-many tables multiplies rows | Aggregate each side in a subquery first, or `COUNT(DISTINCT ...)` |
| Ratio is always 0 | Integer division (PostgreSQL, SQLite, SQL Server) | Multiply by `1.0` or use `AVG(condition)` |
| `NOT IN` returns nothing | Subquery returned a NULL | Use `NOT EXISTS` or filter NULLs out |
| "Unknown column" for an alias | Alias used in `WHERE` | Repeat the expression or wrap in a subquery/CTE |
| Window function in `WHERE` fails | Windows are computed after `WHERE` | Compute in a CTE, filter outside |
| Ties handled wrongly | Wrong ranking function | `ROW_NUMBER` (exactly one), `RANK` (ties, gaps), `DENSE_RANK` (ties, no gaps) |
| Last day of a period missing | `BETWEEN` on a `DATETIME` column | Use `>= start AND < next_period_start` |
| Empty result instead of NULL | Plain `SELECT ... LIMIT 1 OFFSET 1` | Wrap in a scalar subquery (#176) |

## Where to practise SQL beyond LeetCode

| Site | Free tier | Dialects | Best for |
|------|-----------|----------|----------|
| [LeetCode Top SQL 50](https://leetcode.com/studyplan/top-sql-50/) | Yes | MySQL, PostgreSQL, SQL Server, Oracle and others | Interview-style problems with an online judge |
| [DataLemur](https://datalemur.com/) | Partly | PostgreSQL | Data analyst and data science interview questions from real companies |
| [StrataScratch](https://www.stratascratch.com/) | Partly | PostgreSQL, MySQL and others | Large bank of analytics interview questions |
| [SQLBolt](https://sqlbolt.com/) | Yes | SQLite in the browser | Absolute beginners, short interactive lessons |
| [SQLZoo](https://sqlzoo.net/) | Yes | Several | Classic step-by-step exercises |
| [Select Star SQL](https://selectstarsql.com/) | Yes | SQLite in the browser | Learning by analysing one real dataset |
| [PostgreSQL Exercises](https://pgexercises.com/) | Yes | PostgreSQL | Joins, aggregation, recursive CTEs and window functions on one schema |
| [SQL Tutorial by ThoughtSpot (formerly Mode)](https://www.thoughtspot.com/sql-tutorial) | Yes | PostgreSQL | Analytics-style SQL from basic to advanced |
| [DB Fiddle](https://www.db-fiddle.com/) | Yes | MySQL, PostgreSQL, SQLite | Trying a query against several engines quickly |

Our picks: **SQLBolt** if you have never written SQL, **this repo + LeetCode** for interview patterns, **DataLemur or StrataScratch** for analyst roles, **PostgreSQL Exercises** if your job uses PostgreSQL.

## FAQ

**Which dialect should I choose on LeetCode?**
MySQL is the most common choice and matches every solution here. Choose PostgreSQL if your target company uses it; the dialect table above lists what changes.

**Do I need window functions for interviews?**
Yes for most data analyst, analytics engineer and data engineer roles. `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`/`LEAD` and running `SUM() OVER` cover the large majority of questions.

**CTE or subquery?**
They usually produce the same plan in modern engines. Use CTEs when a query has more than one step, because they make the logic readable and easy to test piece by piece.

**Is `COUNT(1)` faster than `COUNT(*)`?**
No meaningful difference in modern MySQL or PostgreSQL; both count rows. `COUNT(column)` is different: it skips NULLs.

**How many SQL problems should I solve before an interview?**
Around 40-60 well-understood problems across all the patterns in this repo is enough for most analyst and backend interviews. Depth matters more than count.

**Why do my results differ from LeetCode's expected output only in order?**
LeetCode compares unordered results for most problems unless the statement asks for an order. When it does, add an explicit `ORDER BY`; never rely on the order a `GROUP BY` happens to produce.

## Where to go next

- Official docs: [MySQL 8.4 window functions](https://dev.mysql.com/doc/refman/8.4/en/window-functions.html), [PostgreSQL window function tutorial](https://www.postgresql.org/docs/current/tutorial-window.html), [SQLite window functions](https://sqlite.org/windowfunctions.html), [SQLite WITH clause](https://www.sqlite.org/lang_with.html).
- Performance: [Use The Index, Luke](https://use-the-index-luke.com/) explains indexing and query plans across databases, the next topic interviewers ask about after correctness.
- Practice: work through the sites in the table above, then time yourself: most interview SQL questions should take 10-20 minutes.

## Contributing

PRs are welcome. Keep entries accurate:

- Add the solution as `solutions/<4-digit number>-<leetcode-slug>.sql`, with a title comment and a one-line `Pattern:` comment.
- Add at least one scenario to `tests/cases.py`, including an edge case (ties, NULLs, empty groups).
- Run `python3 tests/run_tests.py`, then regenerate this README with `python3 tools/build_readme.py`.
- Solutions in other dialects (PostgreSQL, SQL Server) are welcome as separate files with a dialect suffix.

If this helped you, a star helps others find it.

## More free resources
Part of the [Ralpberry Labs](https://github.com/Ralpberry-Labs) open-source collection. See also [Top 100 Open Source](https://github.com/Ralpberry-Labs/top-100-oss).
