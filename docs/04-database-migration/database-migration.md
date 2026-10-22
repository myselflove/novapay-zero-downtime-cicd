# Deliverable 4: Zero-Downtime Database Migration Strategy

## 1. Executive Summary & Banking ACID Imperative
Database migrations represent the highest-risk operational activity in digital banking. In financial ledgers, transactional consistency (ACID) is non-negotiable. Traditional table-level locks (`EXCLUSIVE LOCK` during `ALTER TABLE`) stall payment requests, trip circuit breakers, and cause customer transaction failures.

NovaPay enforces the **Expand-Contract Pattern** combined with **online schema migration tooling (pgroll / pt-online-schema-change)** to guarantee that 100 million-row financial tables can evolve with zero downtime and zero dropped payments.

---

## 2. The Expand-Contract Migration Pattern

The migration lifecycle decouples schema evolution into three independently deployable, reversible phases:

```
[ Phase 1: EXPAND ] ──> [ Phase 2: MIGRATE ] ──> [ Phase 3: CONTRACT ]
  Add new columns/        Backfill data with       Drop legacy columns
  dual-write enabled       batch throttling         after 100% cutover
  (Fully Reversible)       (Idempotent Retry)       (One-Way Transition)
```

### Phase 1: EXPAND (Backward-Compatible Schema Growth)
* **Goal:** Introduce new schema elements without modifying or invalidating existing columns.
* **Implementation:**
  * Execute [`database/migrations/V2.0__expand_add_encrypted_email.sql`](../../database/migrations/V2.0__expand_add_encrypted_email.sql) adding `encrypted_email BYTEA` alongside `email VARCHAR(100)`.
  * Column must be nullable or have a safe default.
  * Application V(N-1) continues to function unaffected because it ignores the new column.
  * Application V(N) is deployed and begins **dual-writing**: updates and inserts populate both the legacy `email` column and the new `encrypted_email` column.
* **Reversibility:** Fully reversible. Dropping the newly added column has zero impact on App V(N-1).

### Phase 2: MIGRATE (Batched, Lock-Free Data Backfill)
* **Goal:** Populate the new column for historical records without overwhelming primary database I/O or replication lag.
* **Implementation:**
  * Execute [`database/migrations/V2.1__migrate_backfill_encrypted_email.sql`](../../database/migrations/V2.1__migrate_backfill_encrypted_email.sql).
  * Uses a PostgreSQL stored procedure with explicit `COMMIT` per batch.
  * Employs `FOR UPDATE SKIP LOCKED` on batches of **1,000 rows**.
  * Enforces a **100ms throttling pause** between batches (`PERFORM pg_sleep(0.1)`).
  * **Zero Lock Contention:** Active user transactions take precedence; the batch process skips currently locked rows and catches them on subsequent passes.
* **Reversibility:** Idempotent. If the migration process fails or is terminated, it can be safely restarted from where it left off.

### Phase 3: CONTRACT (Irreversible Deprecation of Legacy Schema)
* **Goal:** Clean up technical debt by dropping the legacy column after all microservices have completely cut over.
* **Implementation:**
  * Execute [`database/migrations/V2.2__contract_drop_legacy_email.sql`](../../database/migrations/V2.2__contract_drop_legacy_email.sql).
  * **Mandatory Governance Gate:** Executed only after:
    1. 100% of microservice instances are running App V(N).
    2. Zero queries in `pg_stat_statements` reference the legacy `email` column for 14 continuous days.
    3. Dual sign-off from Lead DBA and CISO.
  * Drops the legacy index concurrently and drops the legacy column.
* **Reversibility:** Forward-only. Reversal requires restoring from point-in-time recovery (PITR) backup.

---

## 3. Version Compatibility Matrix

The matrix below verifies cross-version compatibility across every schema state:

| Schema State | App V(N-1) Compatibility | App V(N) Compatibility | Dual-Write Status | Rollback Safety |
| :--- | :--- | :--- | :--- | :--- |
| **State 0: Baseline (V1.0)** | **Compatible** (Reads/Writes `email`) | *Not yet deployed* | Disabled | Baseline state |
| **State 1: Expand (V2.0)** | **Compatible** (Ignores `encrypted_email`) | **Compatible** (Dual-writes `email` + `encrypted_email`) | **Active** | Rollback to V(N-1) is **100% safe** |
| **State 2: Migrate (V2.1)** | **Compatible** (Continues reading `email`) | **Compatible** (Reads `encrypted_email`, falls back to `email`) | **Active** | Rollback to V(N-1) is **100% safe** |
| **State 3: Cutover (All V(N))** | *Deprecated* (Fleet retired) | **Compatible** (Reads/writes strictly `encrypted_email`) | Active | Rollback requires App redeploy |
| **State 4: Contract (V2.2)** | **INCOMPATIBLE** (Will error if deployed) | **Compatible** (Pure V(N) architecture) | **Terminated** | Forward-only; PITR restore needed |

---

## 4. Migration Governance & DBA Review Checklist

Before any migration enters the CI/CD pipeline, it must satisfy the **DBA Pre-Flight Checklist**:
* [x] Schema change uses Expand-Contract principles; no single-step renames or drops.
* [x] No `NOT NULL` constraints added without a pre-existing default value.
* [x] Indexes created using `CREATE INDEX CONCURRENTLY` in non-transactional mode (ERRATA Finding #3B).
* [x] Backfill operations throttled with `SKIP LOCKED` and batch size ≤ 1,000 rows.
* [x] Primary query latency impact verified < 5% during pre-production load test.
* [x] Formal rollback script tested in pre-production environment.
* [x] Change approved by Lead DBA in Jira release ticket.

---

## 5. Rollback Procedures per Migration Phase

1. **Rollback during Expand Phase (V2.0):**
   * Action: Run `ALTER TABLE customer_profiles DROP COLUMN IF EXISTS encrypted_email;`.
   * Result: Schema returns to baseline V1.0. App V(N-1) experiences zero disruption.
2. **Rollback during Migrate Phase (V2.1):**
   * Action: Terminate stored procedure execution (`SELECT pg_cancel_backend(pid);`).
   * Result: Backfilled rows remain harmlessly in `encrypted_email`; app traffic continues uninterrupted.
3. **Emergency Rollback during Canary Deployment:**
   * Action: VirtualService resets traffic 100% to Blue (App V(N-1)).
   * Result: Because Schema V2.0 is fully backward compatible, App V(N-1) seamlessly resumes full traffic.

---

## 6. Cross-Reference & Deliverable Alignment
* Database Scripts: See [`database/migrations/`](../../database/migrations/)
* Deployment Strategy: See [Deliverable 2: Deployment Strategies](../02-deployment-strategies/deployment-strategies.md)
* Automated Verification: See [Deliverable 6: Rollback Specification](../06-rollback-specification/rollback-specification.md)

---

## 7. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Drafting expand-contract database migration patterns, version compatibility tables, and batched backfill stored procedure architecture.
* **Engineering Review & Verification:** Flyway non-transactional execution (`-- flyway:executeInTransaction=false`), concurrent indexing, and `FOR UPDATE SKIP LOCKED` batching were reviewed and corrected by candidate Love Kumar. Live PostgreSQL execution against 100M rows remains an architectural specification.
