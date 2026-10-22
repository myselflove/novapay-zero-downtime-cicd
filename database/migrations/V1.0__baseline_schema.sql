-- ==============================================================================
-- NovaPay Digital Bank - V1.0 Baseline Database Schema
-- Certified for PostgreSQL 16 with pgBouncer connection pooling
-- Compliance: RBI Master Direction on IT Risk (Section 6.1 Audit Trails)
-- ==============================================================================

-- 1. Schema Audit Log Table for Change Governance
CREATE TABLE IF NOT EXISTS schema_audit_log (
    id SERIAL PRIMARY KEY,
    migration_id VARCHAR(50) NOT NULL,
    phase VARCHAR(20) NOT NULL, -- BASELINE, EXPAND, MIGRATE, CONTRACT
    description TEXT NOT NULL,
    executed_by VARCHAR(100) NOT NULL,
    executed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    checksum VARCHAR(64)
);

-- 2. Customer Profiles (Initial Baseline with Plaintext Email)
CREATE TABLE IF NOT EXISTS customer_profiles (
    id BIGSERIAL PRIMARY KEY,
    customer_id VARCHAR(50) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone_masked VARCHAR(20) NOT NULL,
    kyc_status VARCHAR(20) DEFAULT 'VERIFIED',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_customer_profiles_cid ON customer_profiles (customer_id);
CREATE INDEX idx_customer_profiles_email ON customer_profiles (email);

-- 3. Core Bank Accounts
CREATE TABLE IF NOT EXISTS accounts (
    id BIGSERIAL PRIMARY KEY,
    account_number VARCHAR(20) UNIQUE NOT NULL,
    customer_id VARCHAR(50) NOT NULL,
    balance NUMERIC(15, 2) NOT NULL DEFAULT 0.00,
    currency VARCHAR(3) NOT NULL DEFAULT 'INR',
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    version BIGINT NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_positive_balance CHECK (balance >= 0)
);

CREATE INDEX idx_accounts_acc_num ON accounts (account_number);
CREATE INDEX idx_accounts_cust_id ON accounts (customer_id);

-- 4. Financial Payment Transactions
CREATE TABLE IF NOT EXISTS payment_transactions (
    id BIGSERIAL PRIMARY KEY,
    transaction_reference VARCHAR(64) UNIQUE NOT NULL,
    idempotency_key VARCHAR(64) UNIQUE NOT NULL,
    source_account VARCHAR(20) NOT NULL,
    destination_account VARCHAR(20) NOT NULL,
    amount NUMERIC(15, 2) NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'INR',
    payment_type VARCHAR(20) NOT NULL, -- UPI, IMPS, NEFT, RTGS
    status VARCHAR(20) NOT NULL, -- INITIATED, SUCCESS, FAILED, TIMEOUT
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_transactions_ref ON payment_transactions (transaction_reference);
CREATE INDEX idx_transactions_idemp ON payment_transactions (idempotency_key);
CREATE INDEX idx_transactions_created ON payment_transactions (created_at);

-- Record Audit Log Entry
INSERT INTO schema_audit_log (migration_id, phase, description, executed_by)
VALUES ('V1.0', 'BASELINE', 'Baseline banking schema created for accounts and payments', CURRENT_USER);
