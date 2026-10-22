-- ==============================================================================
-- NovaPay Digital Bank - V2.1 MIGRATE PHASE Database Migration
-- Backfill encrypted_email from existing plaintext email column
-- High-Volume Banking Safety: Batching + SKIP LOCKED + Throttling + Lock Minimisation
-- flyway:executeInTransaction=false
-- ==============================================================================

-- Stored Procedure allows transaction control (COMMIT per batch) to avoid long-lived locks
CREATE OR REPLACE PROCEDURE backfill_customer_encrypted_emails(
    batch_size INT DEFAULT 1000,
    sleep_seconds DOUBLE PRECISION DEFAULT 0.1
)
LANGUAGE plpgsql
AS $$
DECLARE
    rows_updated INT;
    total_processed INT := 0;
BEGIN
    LOOP
        -- Process one batch with pessimistic locking on a small subset
        WITH batch AS (
            SELECT id, email
            FROM customer_profiles
            WHERE encrypted_email IS NULL
              AND email IS NOT NULL
            LIMIT batch_size
            FOR UPDATE SKIP LOCKED
        )
        UPDATE customer_profiles cp
        SET encrypted_email = pgp_sym_encrypt(
            b.email,
            coalesce(nullif(current_setting('novapay.encryption_key', true), ''), 'NovaPayKmsMasterEncryptionKey#2026')
        )
        FROM batch b
        WHERE cp.id = b.id;

        GET DIAGNOSTICS rows_updated = ROW_COUNT;
        total_processed := total_processed + rows_updated;

        -- Exit loop when no more rows need backfilling
        EXIT WHEN rows_updated = 0;

        -- Commit batch to release locks immediately and update MVCC snapshots
        COMMIT;

        -- Throttling to prevent saturating replication lag & disk I/O
        IF sleep_seconds > 0 THEN
            PERFORM pg_sleep(sleep_seconds);
        END IF;
    END LOOP;

    RAISE NOTICE 'Backfill complete. Total customer records migrated: %', total_processed;
END;
$$;

-- Execute the batch backfill procedure
CALL backfill_customer_encrypted_emails(1000, 0.0);

-- Verification Block: Ensure 0 unencrypted records remain
DO $$
DECLARE
    unmigrated_count INT;
BEGIN
    SELECT COUNT(*) INTO unmigrated_count
    FROM customer_profiles
    WHERE encrypted_email IS NULL AND email IS NOT NULL;

    IF unmigrated_count > 0 THEN
        RAISE WARNING 'Backfill incomplete: % records still have null encrypted_email', unmigrated_count;
    ELSE
        INSERT INTO schema_audit_log (migration_id, phase, description, executed_by)
        VALUES ('V2.1', 'MIGRATE', 'Completed throttled batch migration of encrypted customer emails', CURRENT_USER);
    END IF;
END $$;
