-- Removes everything the seed files added (and nothing else). Safe to run more than once.

BEGIN;

DELETE FROM task_logs WHERE tid BETWEEN 910000 AND 999999;
DELETE FROM tasks     WHERE id  BETWEEN 900001 AND 900099;
DELETE FROM goals     WHERE id  BETWEEN 90001  AND 90099;
DELETE FROM users     WHERE id  BETWEEN 9001   AND 9003;

COMMIT;
