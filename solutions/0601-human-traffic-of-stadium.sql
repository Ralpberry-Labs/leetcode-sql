-- 601. Human Traffic of Stadium
-- Pattern: gaps and islands. id - ROW_NUMBER() is constant inside a run of consecutive ids.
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
