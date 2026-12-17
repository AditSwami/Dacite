-- Heatmap: completions per day for one user, with zero-count days filled in.
-- Edit the three values in "params" and run in DBeaver.

WITH params AS (
    SELECT
        (SELECT id FROM users WHERE username = 'swami') AS uid,
        DATE '2026-05-01' AS start_date,
        DATE '2026-08-01' AS end_date          -- inclusive
),
days AS (
    SELECT d::date AS day
    FROM params, generate_series(start_date, end_date, INTERVAL '1 day') AS d
),
counts AS (
    SELECT tl.completion_time::date AS day, count(*) AS count
    FROM task_logs tl, params p
    WHERE tl.uid = p.uid
      AND tl.completion_time >= p.start_date
      AND tl.completion_time <  p.end_date + 1   -- half-open, so 23:59:59.999 is kept
    GROUP BY 1
)
SELECT days.day, COALESCE(counts.count, 0) AS count
FROM days
LEFT JOIN counts USING (day)
ORDER BY days.day;
