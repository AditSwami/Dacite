-- Test users. Fixed ids 9001-9003 so the other seed files (and 99_cleanup.sql) can find them.
-- Password for all three: testpass123 (argon2 hash, so they can log in through the API).
-- Safe to run more than once.
-- The "current user" in the other files is the existing user 'swami'; it is not created here.

BEGIN;

INSERT INTO users (id, username, password, created_at, updated_at)
OVERRIDING SYSTEM VALUE
VALUES
    (9001, 'test_alice', '$argon2id$v=19$m=65536,t=3,p=4$6JjamMmaoq3G5tcNCySRBA$YQjS6KzcIpLTjaNd90BB8P/xEvV3bvCIkt5ns40viBU', '2026-04-01 09:00', '2026-04-01 09:00'),
    (9002, 'test_bob',   '$argon2id$v=19$m=65536,t=3,p=4$6JjamMmaoq3G5tcNCySRBA$YQjS6KzcIpLTjaNd90BB8P/xEvV3bvCIkt5ns40viBU', '2026-04-15 09:00', '2026-04-15 09:00'),
    -- carol has no goals, tasks or logs: use her to check an empty heatmap
    (9003, 'test_carol', '$argon2id$v=19$m=65536,t=3,p=4$6JjamMmaoq3G5tcNCySRBA$YQjS6KzcIpLTjaNd90BB8P/xEvV3bvCIkt5ns40viBU', '2026-05-01 09:00', '2026-05-01 09:00')
ON CONFLICT (id) DO NOTHING;

COMMIT;
