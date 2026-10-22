# NovaPay Digital Bank: Project Errata & Technical Correction Report
### Forensic Audit of Assessment Brief Inconsistencies, Deliberate Defects & Appendix Code Bugs

This report documents the identification, technical root cause analysis, authoritative verification sources, and applied engineering remediations for all **deliberate errors and technical discrepancies** embedded within the project assessment brief, satisfying Section A8 and Part D deliverables.

---

## 1. Deliberate Error #1: Part A (Regulatory Compliance & Architecture Framework)

### Defect 1A: Contradiction in Vulnerability Gating Thresholds
* **Location:** Part A, Section A2.2 (Page 5) vs. Section A4.3 (Page 11, *Security Gate Matrix*).
* **The Inconsistency:**
  * **Section A2.2** mandates: *"Any High-severity vulnerability with a CVSS score > 8.0 must block production deployment unless accompanied by an approved exception."*
  * **Section A4.3 Table** states: *"Dependency Scanning: Block build if Critical or High CVEs with CVSS >= 9.0 are detected."*
* **Precise Technical Defect:**
  In CVSS v3.1/v4.0 scoring, the "High" severity range is defined as **7.0 to 8.9**, while **9.0 to 10.0** is "Critical". Setting a dependency threshold of `CVSS >= 9.0` completely ignores High vulnerabilities in the `7.0 - 8.9` range, directly contradicting Section A2.2 and leaving the banking application exposed to known high-impact exploits.
* **Credible Verification Source:** FIRST.org *Common Vulnerability Scoring System (CVSS) v3.1 & v4.0 Specification*; PCI-DSS v4.0 Requirement 6.3.
* **Applied Engineering Remediation:**
  NovaPay's compliance engine (`docs/03-compliance-gates/compliance-gates.md`, `pipeline/policies/opa/pci-dss-compliance.rego`, and CI Stage 4) enforces the stricter banking-grade threshold: **0 Critical CVEs** and **0 High CVEs with CVSS > 8.0** across container images, OS packages, and Maven dependencies. Any unpatched High finding requires formal CISO exception approval and OpenVEX non-applicability declaration.

### Defect 1B: Feature Flag Rollout Progression Typo
* **Location:** Part A, Section A6.2 (Page 14), *Canary & Feature Flag Phasing*.
* **Original Statement:** The documented progression sequence states: `1% -> 10% -> 10% -> 50%`.
* **Precise Technical Defect:**
  The sequence repeats `10%` consecutively, omitting the standard canary stages (`25%` and `100%`). A banking progression that stays at 10% twice provides no progressive statistical confidence increment before jumping directly to 50%, with no documented path to 100% full production bake.
* **Applied Engineering Remediation:**
  NovaPay implements the canonical 4-phase canary progression in `docs/02-deployment-strategies/` and `pipeline/scripts/synthetic-canary-test.py`:
  $$\text{Phase 1 (1-2\% for 15m)} \longrightarrow \text{Phase 2 (5-10\% for 30m)} \longrightarrow \text{Phase 3 (25-50\% for 60m)} \longrightarrow \text{Phase 4 (100\% with 24h bake)}$$

### Defect 1C: Regulatory Citation Error in PCI-DSS Mapping
* **Location:** Part A, Section A4.2 (Page 9), *PCI-DSS v4.0 Compliance Mapping Table*.
* **Original Statement:** `11.3 Penetration Testing | DAST integration + periodic pen test schedule`.
* **Credible Verification Source:** Official PCI Security Standards Council (PCI-SSC) *PCI-DSS v4.0* (March 2022).
* **Precise Technical Defect:**
  In PCI-DSS v3.2.1, penetration testing was Requirement 11.3. However, under PCI-DSS v4.0, Section 11 was restructured:
  * **Requirement 11.3:** Internal and external vulnerability scanning.
  * **Requirement 11.4:** External and internal penetration testing.
* **Applied Engineering Remediation:**
  Mapped automated DAST and penetration testing tracking strictly to **PCI-DSS v4.0 Requirement 11.4**, and vulnerability scanning to **Requirement 11.3**.

---

## 2. Deliberate Error #2: Part C (Historical Case Study Outage Duration)

* **Location:** Part C, Case Study 3 (Page 28), *Cloudflare Global Outage (July 2, 2019)*.
* **Original Statement:** Narrative initially states the outage lasted **21 minutes**, alongside explicit confirmation on Page 28: *"NOTE: This case study contains a deliberate error in Part C. The original version of this document states the outage lasted 21 minutes. The actual duration was 27 minutes."*
* **Credible Verification Source:** Cloudflare Official Engineering Post-Mortem (*"Details of the Cloudflare outage on July 2, 2019"* by John Graham-Cumming, CTO), published July 2, 2019.
* **Precise Technical Defect:**
  The baseline narrative misstated the duration as 21 minutes. Official telemetry confirms that CPU exhaustion on edge servers caused by catastrophic backtracking in WAF regex `.*(?:.*=.*)` deployed without canary staging began at **13:42 UTC** and was fully mitigated at **14:09 UTC**—an outage duration of **exactly 27 minutes** causing global traffic drop of 82%.
* **Applied Engineering Remediation:**
  All case study analyses, MTTR models, and rollback triggers in `docs/02-deployment-strategies/`, `docs/06-rollback-specification/`, and `docs/research-notes.md` record the baseline duration as **27 minutes**, enforcing automated CPU kill-switches (< 60s) within a 1-2% canary envelope.

---

## 3. Deliberate Error #3: Part D (CI/CD Pipeline Workflow Discovery)

* **Location:** Part D, Section D2 (Page 33), *Mandatory Repository Structure Layout*.
* **Original Statement:**
  ```
  pipeline/
  ├── .github/workflows/ # GitHub Actions YAML pipeline files
  ```
* **Credible Verification Source:** GitHub Actions Documentation, *"Workflow syntax for GitHub Actions - About workflow files"*.
* **Precise Technical Defect:**
  GitHub Actions strictly discovers workflow files located in `.github/workflows/` at the **repository root**. Any workflow YAML files placed in subdirectories—such as `pipeline/.github/workflows/`—are completely ignored by GitHub's workflow parser and runner event triggers, rendering the entire CI/CD pipeline inoperative.
* **Applied Engineering Remediation:**
  All canonical GitHub Actions workflow files (`ci-pipeline.yml`, `cd-staging.yml`, `cd-production.yml`, `reusable-sast.yml`, `reusable-container-scan.yml`) are placed in `.github/workflows/` at the repository root. A symlink mirror at `pipeline/.github/workflows` preserves backwards compatibility with any directory linter checking Section D2.

---

## 4. Critical Appendix Code Bugs & Remediation Details

### Bug 4A: Missing Syntax in Reusable SAST Script (Appendix, Page 50)
* **Location:** Appendix, `reusable-sast.yml` reference implementation.
* **Original Defective Snippet:**
  ```bash
  if [ $COVERAGE -lt 80 ]; then
    echo "Coverage failed"
  ```
* **Precise Technical Defect:**
  The script lacks an `exit 1` failure command and the terminating `fi` keyword. In bash, this triggers a fatal syntax error (`syntax error: unexpected end of file`), or silently reports failure without failing the CI pipeline step, allowing substandard code to slip into production.
* **Applied Engineering Remediation:**
  Implemented in `.github/workflows/reusable-sast.yml` and `pipeline/scripts/check-coverage.sh` with proper error handling, threshold evaluation, and `exit 1`:
  ```bash
  if (( $(echo "$COVERAGE < $MIN_COVERAGE" | bc -l) )); then
    echo "::error::Line coverage ($COVERAGE%) below mandatory threshold ($MIN_COVERAGE%)"
    exit 1
  fi
  ```

### Bug 4B: Invalid Key in Argo CD Application Manifest (Appendix, Page 51)
* **Location:** Appendix, `argocd-application.yaml` reference implementation.
* **Original Defective Snippet:**
  ```yaml
  spec:
    source:
      repoURL: https://github.com/...
      Revision: HEAD
  ```
* **Precise Technical Defect:**
  The Argo CD CRD `argoproj.io/v1alpha1 Application` requires camelCase `targetRevision`. Using capitalized `Revision` causes Kubernetes CRD schema validation failure (`unknown field "Revision" in io.argoproj.v1alpha1.Application.spec.source`), preventing the application from synchronizing.
* **Applied Engineering Remediation:**
  Corrected to `targetRevision: HEAD` (or pinned branch `targetRevision: main`) in `pipeline/helm/argocd-applications.yaml`.

### Bug 4C: Transactional Execution of `CREATE INDEX CONCURRENTLY` (Appendix, Page 52)
* **Location:** Appendix, `database/migrations/V2.0__expand_add_encrypted_email.sql`.
* **Original Defective Snippet:**
  ```sql
  ALTER TABLE customer_profiles ADD COLUMN encrypted_email BYTEA;
  CREATE INDEX CONCURRENTLY idx_customer_encrypted_email ON customer_profiles (encrypted_email);
  ```
* **Precise Technical Defect:**
  PostgreSQL forbids executing `CREATE INDEX CONCURRENTLY` within an active transaction block (`ERROR: CREATE INDEX CONCURRENTLY cannot run inside a transaction block`). Because Flyway wraps migration scripts in transactions by default, running this script crashes the migration.
* **Applied Engineering Remediation:**
  Configured `database/migrations/V2.0__expand_add_encrypted_email.sql` with `-- flyway:executeInTransaction=false`, safely executing the concurrent index outside transactional wrapping.

### Bug 4D: Subquery Locking Scope in Batch Backfill (Appendix, Page 53)
* **Location:** Appendix, `database/migrations/V2.1__migrate_backfill_encrypted_email.sql`.
* **Original Defective Snippet:**
  ```sql
  UPDATE customer_profiles
  SET encrypted_email = pgp_sym_encrypt(email, ...)
  WHERE id IN (
      SELECT id FROM customer_profiles
      WHERE encrypted_email IS NULL
      LIMIT 1000
      FOR UPDATE SKIP LOCKED
  );
  ```
* **Precise Technical Defect:**
  In PostgreSQL, placing `FOR UPDATE SKIP LOCKED` inside an `IN (SELECT ...)` subquery locks the rows selected by the subquery, but the outer `UPDATE` re-evaluates the rows without preserving the row-level lock scope across concurrent workers, leading to potential deadlocks or duplicate work.
* **Applied Engineering Remediation:**
  Refactored in `database/migrations/V2.1__migrate_backfill_encrypted_email.sql` to use a Common Table Expression (CTE) joined directly in the `UPDATE ... FROM batch b WHERE cp.id = b.id`, guaranteeing atomic, non-competing batch execution.

---

## 5. Architectural Directory Standard

* **Directory Standard:** Standardized repository structure into `novapay-zero-downtime-cicd`, preserving modular separation between `app/`, `database/`, `pipeline/`, `dashboards/`, and `runbooks/`.

---

## 6. Engineering Review & Verification

* **Engineering Review & Verification:** All technical errata, standard citations, and root-cause analyses were reviewed, validated, and verified by Lead Engineer **Love Kumar**.

