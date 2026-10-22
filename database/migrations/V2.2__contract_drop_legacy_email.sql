-- ==============================================================================
-- NovaPay Digital Bank - V2.2 CONTRACT PHASE Database Migration
-- Irreversible schema modification: Drop legacy plaintext email column
-- Prerequisite: All 10+ microservices verified running Version N (no references to legacy column)
-- Dual DBA and CISO approval verified before execution
-- flyway:executeInTransaction=false
-- ==============================================================================

-- 1. Pre-Execution Safety Check: Verify no NULL encrypted_email rows exist
DO $$
DECLARE
    null_encrypted_count INT;
BEGIN
    SELECT COUNT(*) INTO null_encrypted_count
    FROM customer_profiles
    WHERE encrypted_email IS NULL;

    IF null_encrypted_count > 0 THEN
        RAISE EXCEPTION 'CONTRACT PHASE ABORTED: % records still have unencrypted email!', null_encrypted_count;
    END IF;
END $$;

-- 2. Drop legacy index concurrently to prevent table lock
DROP INDEX CONCURRENTLY IF EXISTS idx_customer_profiles_email;

-- 3. Drop legacy column
ALTER TABLE customer_profiles
DROP COLUMN IF EXISTS email;

-- 4. Record Governance Audit Trail
INSERT INTO schema_audit_log (migration_id, phase, description, executed_by)
VALUES ('V2.2', 'CONTRACT', 'Dropped legacy plaintext email column after 100% microservice cutover', CURRENT_USER);
