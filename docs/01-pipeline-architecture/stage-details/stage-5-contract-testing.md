# Stage 5: Contract & Integration Testing Specification

## 1. Stage Overview
* **Stage ID:** `STAGE-05-CONTRACT-TESTING`
* **Canonical Role:** Consumer-driven contract verification, ephemeral multi-service integration tests, and database schema compatibility checks.
* **Tooling:** Pact Framework (Pact JVM 4.6+), Testcontainers 1.19+ (PostgreSQL, Redis), Spring Cloud Contract.
* **SLA Target:** < 4 minutes.

## 2. Configuration Parameters
* **Pact Broker Integration:** Centralized contract store hosting provider and consumer verification matrices.
* **Ephemeral Persistence:** Testcontainers spins up an identical PostgreSQL 16 image in Docker with identical collation, extensions (`pgcrypto`), and pgBouncer parameters.
* **Idempotency Verification:** Every test executes duplicate requests to confirm zero duplicate account debit operations.

## 3. Thresholds & Pass/Fail Criteria
* **Contract Compatibility Pass Rate:** Strictly **100%** (Zero broken consumer expectations).
* **API Backward Compatibility:** All existing fields must remain available; breaking schema changes reject build.
* **Database Migration Smoke Test:** Flyway schema migration scripts (`V1.0`, `V2.0`, `V2.1`) must execute on clean DB with zero SQL syntax errors.

## 4. Failure Modes & Remediation
* **Failure: Broken Contract with Mobile Banking App**
  * *Root Cause:* Renamed response field `transactionReference` to `txRef`.
  * *Remediation:* Maintain backward-compatible property alias using `@JsonProperty("transactionReference")`.
* **Failure: Database Connection Pool Exhaustion in Integration Test**
  * *Root Cause:* Unclosed database connections in repository call.
  * *Remediation:* Ensure all database operations run within managed Spring `@Transactional` blocks.

## 5. Regulatory Alignment
* **RBI Master Direction Chapter III:** Mandatory comprehensive pre-release testing.
* **NPCI UPI Procedural Guidelines:** High-reliability transaction exchange specifications.

---

## 6. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Technical stage specification modeling, failure mode trees, and regulatory mapping.
* **Engineering Review & Verification:** All thresholds, configurations, tooling parameters, and remediation procedures were reviewed and verified by the candidate (Love Kumar).
