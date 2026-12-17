-- Test goals. Fixed ids 90001-90099. Needs 01_users.sql (and the user 'swami') first.
-- Safe to run more than once.

BEGIN;

INSERT INTO goals (id, uid, title, description, status, deadline, created_at, updated_at)
OVERRIDING SYSTEM VALUE
VALUES
    -- current user (swami)
    (90001, (SELECT id FROM users WHERE username = 'swami'), 'Learn Postgres',      'Work through window functions and indexing',  'active', '2026-12-31', '2026-04-20', '2026-04-20'),
    (90002, (SELECT id FROM users WHERE username = 'swami'), 'Run a half marathon', 'Train four times a week until race day',      'active', '2026-10-15', '2026-04-25', '2026-04-25'),
    (90003, (SELECT id FROM users WHERE username = 'swami'), 'Read 6 books',        'One book a month over the summer',            'closed', '2026-09-30', '2026-04-28', '2026-09-30'),
    (90004, (SELECT id FROM users WHERE username = 'swami'), 'Learn Spanish',       'Not started yet, queued for next year',       'queued', '2027-06-30', '2026-11-01', '2026-11-01'),
    -- test_alice
    (90011, 9001, 'Ship side project',   'Build and launch the MVP by the fall',        'active', '2026-11-01', '2026-04-10', '2026-04-10'),
    (90012, 9001, 'Daily journaling',    'Write at least a paragraph every day',        'active', '2026-12-31', '2026-04-10', '2026-04-10'),
    -- test_bob
    (90021, 9002, 'Clean the garage',    'Sort, donate and organise everything',        'closed', '2026-07-01', '2026-05-30', '2026-06-30')
ON CONFLICT (id) DO NOTHING;

COMMIT;
