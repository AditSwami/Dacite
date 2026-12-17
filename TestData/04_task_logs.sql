-- Test task logs for the heatmap. task_logs has no foreign keys, so this file runs on its own;
-- its gid/tid values match the ids in 02_goals.sql / 03_tasks.sql when those are loaded too.
-- Test rows are marked by tid 910000-999999. Re-running replaces them (counts are deterministic).
--
--   swami      : 2026-05-01 .. 2026-09-30, 0-5 completions a day (some empty days)
--   test_alice : same range, sparser (0-2 a day), so you can check the uid filter
--   test_bob   : June 2026 only
--   test_carol : nothing (empty heatmap)
--   + edge cases for swami around midnight and the range boundaries (tid 990000+)

BEGIN;

DELETE FROM task_logs WHERE tid BETWEEN 910000 AND 999999;

-- swami: count per day = hash of the date mod 6 -> 0..5
INSERT INTO task_logs (uid, gid, tid, creation_time, completion_time)
SELECT
    (SELECT id FROM users WHERE username = 'swami'),
    90001 + (n % 3),                                            -- spread across goals 90001-90003
    910000 + row_number() OVER (ORDER BY d, n),
    d + (n * 2 + 8) * INTERVAL '1 hour' - INTERVAL '3 days',    -- created 3 days earlier
    d + (n * 2 + 8) * INTERVAL '1 hour'                         -- completed 08:00, 10:00, ...
FROM generate_series('2026-05-01'::timestamp, '2026-09-30'::timestamp, INTERVAL '1 day') AS d
CROSS JOIN LATERAL generate_series(1, abs(hashtext('swami' || d::date::text)) % 6) AS n;

-- test_alice: 0..2 a day
INSERT INTO task_logs (uid, gid, tid, creation_time, completion_time)
SELECT
    9001,
    90011 + (n % 2),
    920000 + row_number() OVER (ORDER BY d, n),
    d + INTERVAL '7 hours' - INTERVAL '1 day',
    d + (n + 18) * INTERVAL '1 hour'
FROM generate_series('2026-05-01'::timestamp, '2026-09-30'::timestamp, INTERVAL '1 day') AS d
CROSS JOIN LATERAL generate_series(1, abs(hashtext('alice' || d::date::text)) % 3) AS n;

-- test_bob: 1..3 a day in June only
INSERT INTO task_logs (uid, gid, tid, creation_time, completion_time)
SELECT
    9002,
    90021,
    930000 + row_number() OVER (ORDER BY d, n),
    d - INTERVAL '2 days',
    d + (n + 12) * INTERVAL '1 hour'
FROM generate_series('2026-06-01'::timestamp, '2026-06-30'::timestamp, INTERVAL '1 day') AS d
CROSS JOIN LATERAL generate_series(1, 1 + abs(hashtext('bob' || d::date::text)) % 3) AS n;

-- swami edge cases
INSERT INTO task_logs (uid, gid, tid, creation_time, completion_time) VALUES
    ((SELECT id FROM users WHERE username = 'swami'), 90001, 990001, '2026-04-29 10:00',        '2026-04-30 23:59:59.999'), -- just before 05-01
    ((SELECT id FROM users WHERE username = 'swami'), 90001, 990002, '2026-07-30 10:00',        '2026-07-31 23:59:59.999'), -- last instant of 07-31
    ((SELECT id FROM users WHERE username = 'swami'), 90002, 990003, '2026-07-30 10:00',        '2026-08-01 00:00:00'),     -- first instant of 08-01
    ((SELECT id FROM users WHERE username = 'swami'), 90002, 990004, '2026-07-31 22:00',        '2026-08-01 00:00:00'),     -- two on the same instant
    ((SELECT id FROM users WHERE username = 'swami'), 90003, 990005, '2026-08-01 00:00',        '2026-08-01 00:00:00'),     -- created == completed
    ((SELECT id FROM users WHERE username = 'swami'), 90001, 990006, '2026-09-29 10:00',        '2026-10-01 00:00:00');     -- just after 09-30

COMMIT;
