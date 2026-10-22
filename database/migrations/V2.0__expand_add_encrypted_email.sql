-- ==============================================================================
-- NovaPay Digital Bank - V2.0 EXPAND PHASE Database Migration
-- Compliant with: Zero-Downtime Expand-Contract Pattern
-- Regulatory Mapping: RBI Section 5.4 (Encryption of PII), PCI-DSS Req 3.4
-- flyway:executeInTransaction=false
-- ==============================================================================

-- EXPAND PHASE: Add new encrypted_email column alongside existing email.
-- Backward Compatibility: Application V(N-1) continues reading/writing legacy 'email'.
-- Application V(N) dual-writes to both 'email' and 'encrypted_email'.

ALTER TABLE customer_profiles
ADD COLUMN IF NOT EXISTS encrypted_email BYTEA;

-- IMPORTANT PG ARCHITECTURE NOTE (from ERRATA technical finding):
-- CREATE INDEX CONCURRENTLY cannot run inside a multi-statement transaction block.
-- When executing via Flyway, execute in non-transactional mode or via standalone psql script:
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_customer_encrypted_email
ON customer_profiles (encrypted_email);

-- Insert Governance and Audit Log Record
INSERT INTO schema_audit_log (migration_id, phase, description, executed_by)
VALUES ('V2.0', 'EXPAND', 'Added backward-compatible encrypted_email BYTEA column for PII protection', CURRENT_USER);
