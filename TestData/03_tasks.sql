-- Test tasks (open tasks; completed ones are deleted by the app and only live on in task_logs).
-- Fixed ids 900001-900099. Needs 02_goals.sql first. Safe to run more than once.

BEGIN;

INSERT INTO tasks (id, gid, title, description, status, deadline, created_at, updated_at)
OVERRIDING SYSTEM VALUE
VALUES
    (900001, 90001, 'Read the CTE chapter',       'Postgres docs, section 7.8',       FALSE, '2026-12-20', '2026-12-01', '2026-12-01'),
    (900002, 90001, 'Write a heatmap query',      'GROUP BY completion date',         FALSE, '2026-12-22', '2026-12-10', '2026-12-10'),
    (900003, 90001, 'Add an index on task_logs',  NULL,                               FALSE, '2026-12-28', '2026-12-10', '2026-12-10'),
    (900004, 90002, 'Long run 18km',              'Easy pace',                        FALSE, '2026-10-10', '2026-10-01', '2026-10-01'),
    (900005, 90004, 'Pick a course',              NULL,                               FALSE, '2027-01-15', '2026-11-01', '2026-11-01'),
    (900011, 90011, 'Set up CI',                  'GitHub Actions',                   FALSE, '2026-10-20', '2026-10-01', '2026-10-01'),
    (900012, 90012, 'Journal entry',              NULL,                               FALSE, '2026-12-18', '2026-12-17', '2026-12-17')
ON CONFLICT (id) DO NOTHING;

COMMIT;
