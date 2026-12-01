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
{{TOC}}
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

{{CATALOGUE}}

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
