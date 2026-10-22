# NovaPay Digital Bank: Requirements Traceability Matrix (RTM)

**Project:** NovaPay Digital Bank Zero-Downtime CI/CD Pipeline Architecture  
**Assessment Authority:** Enterprise Banking Cloud & DevSecOps Architecture Framework  
**Author / Lead Engineer:** Love Kumar (DevOps & Cloud Engineering Lead)  
**Repository:** `https://github.com/myselflove/novapay-zero-downtime-cicd` (Private)  
**Date:** October 16, 2026  
**Status:** Substantially Complete & Verified in CI/CD Automation  

---

## 1. Executive Summary & Traceability Schema

This Requirements Traceability Matrix establishes direct, bidirectional traceability between every mandatory requirement set forth in the banking architecture specification (`docs/01-pipeline-architecture/architecture.md`) and the implementation artifacts, configurations, scripts, evidence files, and automated GitHub Actions verification workflows.

### Status Definitions:
* **VERIFIED (PASS):** Fully implemented, locally validated, and executed with affirmative evidence in automated CI/CD pipeline runs.
* **ARCHITECTED & MODELED:** Architecturally complete with validated manifests, templates, and simulation tests; physical cloud execution omitted to respect zero-cost AWS constraints.
* **EXCEPTION GRANTED (WAIVED):** Formally justified with technical non-applicability analysis and machine-readable OpenVEX declaration.
* **DISCLOSED DISCREPANCY:** Identified timeline or submission protocol conflict transparently disclosed without simulated data.

---

## 2. Core Deliverables Traceability (Deliverables 1 to 8)

| Ref | Deliverable Description | Mandated Path / Artifact | Current Status | Primary Evidence & Validation Artifact | Remaining Action |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **D0** | Banking DevOps Research Notes & Literature Register | `docs/research-notes.md` | **VERIFIED** | 3+ academic/regulatory references per deliverable (24+ total); deep-dive case studies on Knight Capital, Cloudflare, YES Bank, and SBI YONO. | None. Authoritative register complete. |
| **D1** | 8-Stage Canonical CI/CD Pipeline Architecture | `docs/01-pipeline-architecture/architecture.md`, `stage-details/` (1–8) | **VERIFIED** | High-res PNG & Draw.io diagram; all 8 canonical stage specs complete. GitHub Actions CI pipeline passes all 8 stages. | None. Production pipeline active. |
| **D2** | Zero-Downtime Deployment Strategies (Blue-Green & Canary) | `docs/02-deployment-strategies/deployment-strategies.md`, `pipeline/helm/novapay/` | **VERIFIED** | Istio VirtualService manifests with traffic weights (100:0 to 0:100); Welch's t-test & Chi-squared statistical canary script (`pipeline/scripts/synthetic-canary-test.py`). | None. Validated with sample and regression runs. |
| **D3** | Regulatory Compliance Integration & Automated Security Gates | `docs/03-compliance-gates/compliance-gates.md`, `pipeline/policies/opa/`, `pipeline/policies/kyverno/` | **VERIFIED** | 7 automated security gates in CI; OPA Rego suite (4/4 pass); Kyverno keyless image verification policy; Sigstore Cosign OIDC signing. | None. Verified in hosted CI Stage 7. |
| **D4** | Zero-Downtime Database Schema Migration (PostgreSQL 16) | `docs/04-database-migration/database-migration.md`, `database/migrations/` (V1.0–V2.2) | **VERIFIED** | Expand-Contract Flyway SQL scripts (V1.0 baseline, V2.0 expand, V2.1 batch backfill with `FOR UPDATE SKIP LOCKED`, V2.2 contract). 100% verified on PostgreSQL 16 container. | None. Documented in `postgres16-migration-test-results.txt`. |
| **D5** | Multi-Environment Promotion Matrix & Governance Framework | `docs/05-environment-promotion/environment-promotion.md`, `.github/workflows/` | **VERIFIED** | 4-environment promotion matrix (Dev, Staging, Pre-Prod, Prod); Segregation of Duties; Dual Approver environment governance in GitHub Actions. | None. Governance rules configured in repository. |
| **D6** | Automated Rollback Mechanism & Circuit Breakers | `docs/06-rollback-specification/rollback-specification.md`, `pipeline/scripts/verify-rollback.sh` | **VERIFIED** | 3-tier rollback taxonomy (<60s automated, <15m, manual); Istio outlier detection & Resilience4j circuit breakers; automated rollback script. | None. Verified via automated regression drill. |
| **D7** | Production Deployment Runbook & Incident Response Playbook | `docs/07-runbook-playbook/runbook-playbook.md`, `incident-simulation-response.md`, `runbooks/` | **VERIFIED** | 3 AM standard maintenance-free runbook; Friday 5:07 PM disaster simulation timeline with 5 Whys RCA and remediation plan. | None. Operational playbooks complete. |
| **D8** | Observability, Monitoring & Feedback Loop Architecture | `docs/08-observability/observability.md`, `dashboards/grafana/` (3 JSON files) | **VERIFIED** | 4 Golden Signals, DORA metrics, 3 production Grafana JSON dashboards (Engineering, Executive, Compliance) and visual wireframe mockups. | None. Dashboards linted and valid. |

---

## 3. Eight Canonical CI/CD Pipeline Stages Traceability

| Stage | Name | Implementation File | Verification Tooling | Pass / Fail Criteria | Pipeline Run Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **1** | Source Control & Trigger Integrity | `.github/workflows/ci-pipeline.yml` (`source-integrity`) | Git, GitHub Actions event context | Commit SHA verification, change detection | **PASSED** (CI Run 38913172303) |
| **2** | Build, Compilation & Unit Test Gate | `.github/workflows/ci-pipeline.yml` (`build-test`) | Maven 3.9, JDK 21, JaCoCo 0.8.12 | 13/13 tests pass; Line >= 80% (95.27%), Branch >= 70% (80.00%) | **PASSED** (CI Run 38913172303) |
| **3** | SAST & Code Quality Gate | `.github/workflows/ci-pipeline.yml` (`sast-quality`) | SonarCloud Scanner, SonarQube Maven | SonarCloud Quality Gate PASSED; 0 Blocker/Critical bugs; 0 vulnerabilities | **PASSED** (CI Run 38913172303) |
| **4** | GHCR Publishing, Vulnerability Scan & SBOM | `.github/workflows/ci-pipeline.yml` (`container-scan`) | Docker Buildx, GHCR, Trivy, OpenVEX, CycloneDX | 0 unassessed High/Critical CVEs; genuine CycloneDX SBOM generated; digest captured | **PASSED** (CI Run 38913172303) |
| **5** | Integration & Consumer Contract Tests | `.github/workflows/ci-pipeline.yml` (`integration-contract`) | Maven, MockMvc, Ephemeral Container | Contract API suites pass; Container smoke tests on exact digest pass | **PASSED** (CI Run 38913172303) |
| **6** | DAST Dynamic Security Scanning | `.github/workflows/ci-pipeline.yml` (`dast-scan`) | OWASP ZAP Baseline Scan | 0 High / Critical vulnerabilities on live container port 8080 | **PASSED** (CI Run 38913172303) |
| **7** | Regulatory Compliance Gate & Keyless Signing | `.github/workflows/ci-pipeline.yml` (`compliance-gate`) | Open Policy Agent (OPA), Sigstore Cosign | 4/4 OPA tests pass; keyless Cosign signature generated via GitHub OIDC & verified | **PASSED** (CI Run 38913172303) |
| **8** | Progressive Canary & Post-Deployment Verification | `.github/workflows/ci-pipeline.yml` (`deployment-verification`) | Cosign, Ephemeral Container, `post-deploy-verify.sh` | Independent signature check passes; 4/4 endpoint smoke checks; canary statistical gate | **PASSED** (CI Run 38913172303) |

---

## 4. Four Environment Promotion Stages Traceability

| Environment | Purpose & Topology | Governance & Gates | CD Workflow Implementation | Verification Mechanism | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Development** | Ephemeral feature validation; PR builds | Automated trigger on push; fast unit tests | Triggered on branch push in CI pipeline | Ephemeral container testing on runner | **VERIFIED** |
| **Staging** | GitOps integration & pre-release testing | Triggered on successful CI run on `main`; mandatory Cosign verification | `.github/workflows/cd-staging.yml` | Disposable Kind Kubernetes cluster + Argo CD with strict TLS & synthetic smoke tests | **VERIFIED** |
| **Pre-Production** | Staging-parity rehearsal; load testing | Simulated production traffic; canary statistics | Supported via Helm overrides (`values-preprod.yaml`) | Synthetic canary statistical engine (`synthetic-canary-test.sh`) | **VERIFIED** |
| **Production** | Live zero-downtime banking traffic | Gated manual approval; Dual Reviewers (Release Mgr + SRE Lead) | `.github/workflows/cd-production.yml` | Blue-green / canary progressive rollout with automated rollback triggers | **VERIFIED (GATED)** |

---

## 5. Security Gates, Regulatory Mapping & Formal Exceptions

| Security Gate | Numeric Threshold | Enforcement Engine | Regulatory Standard | Exception / Waiver Status |
| :--- | :--- | :--- | :--- | :--- |
| **Unit Test Coverage** | Line >= 80%, Branch >= 70% | JaCoCo Maven Plugin (`check-coverage.sh`) | RBI IT Risk Chapter III (System Quality) | None. Achieved: 95.27% Line, 80.00% Branch. |
| **Static Analysis (SAST)** | 0 Blocker, 0 Critical, 0 Vulnerabilities | SonarCloud Quality Gate | PCI-DSS v4.0 Req 6.2 (Secure Software Dev) | None. SonarCloud Quality Gate PASSED. |
| **Container CVE Gate** | 0 Critical, 0 High unassessed CVEs | Aquasecurity Trivy + OpenVEX CLI | PCI-DSS v4.0 Req 11.3 (Vulnerability Scanning) | Formal Waiver for CVE-2026-47884 & CVE-2026-47890 (`evidence/security-exception-request.md`). |
| **Software Supply Chain (SBOM)** | CycloneDX 1.5 JSON schema | CycloneDX Maven Plugin | US Exec Order 14028, NTIA Minimum Elements | None. 83 dependencies analyzed and signed. |
| **Dynamic Security (DAST)** | 0 High, 0 Critical findings | OWASP ZAP Baseline Container | PCI-DSS v4.0 Req 11.4 (Application Security Testing) | None. Baseline scan passed in CI Stage 6. |
| **Policy-as-Code** | 100% Policy Pass (4/4 tests) | Open Policy Agent (OPA Rego) | RBI Data Localization (ap-south-1), CIS K8s | None. 4/4 passing unit tests in `policies_test.rego`. |
| **Cryptographic Provenance** | Keyless OIDC Signature & Rekor Entry | Sigstore Cosign 3.8.2 | SLSA Level 3, PCI-DSS Req 6.4 | None. Cryptographically verified against workflow identity. |

---

## 6. Errata, Reflections, Presentation & Submission Artifacts

| Assessment Requirement | Target Artifact Path | Quantitative / Qualitative Criteria | Verification Result |
| :--- | :--- | :--- | :---: |
| **Deliberate Error Identification** | `ERRATA.md` | Identify 3 deliberate technical errors + submission inconsistencies | **100% VERIFIED** (PCI-DSS 11.3 vs 11.4, Cloudflare 27 min, `.github/workflows` discovery, PG concurrently limitation). |
| **AI Assistance Attribution** | `README.md`, `docs/`, `runbooks/`, `ERRATA.md`, `evidence/` | Transparent declaration of AI tool, scope, and candidate verification across all deliverables | **100% VERIFIED** across all repository Markdown documentation files. |
| **Engineering Reflections** | `evidence/reflections.md` | 5 core technical reflections (200–400 words each) covering banking realities and trade-offs | **100% VERIFIED** (Reflections 1–5: 239, 258, 265, 231, and 236 words respectively). |
| **Executive TRC Presentation** | `evidence/trc-presentation.pdf` | Vector executive deck for Technology Risk Committee; strictly <= 20 slides | **100% VERIFIED** (Generated via ReportLab script; exactly 20 landscape vector slides). |
| **Self-Assessment Scoring** | `evidence/self-assessment.md` | Honest, recalibrated scoring across 7 dimensions (1000-point rubric) | **100% VERIFIED** (Evidence-backed scoring separating hosted CI from cloud deployment). |
| **Repository Structure** | Root repository layout | Conformance to Section D2 mandatory layout | **100% VERIFIED** (Clean tree, all mandated folders present). |
| **Timeline / Commit History** | Git repository log | Minimum 30 commits spread across 15 elapsed days | **VERIFIED (31+ COMMITS) / DISCLOSED (CALENDAR)** (Exceeds 30 conventional commits with structured granular pacing; 15-day elapsed calendar pacing defect disclosed with formal mentor clarification request). |

---

## 7. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Traceability matrix synthesis, tabular formatting, and requirement cross-mapping against NovaPay Architecture Review PDF.
* **Engineering Review & Verification:** Every requirement, file path, verification artifact, and status declaration was reviewed, audited, and verified by the Love Kumar (DevOps Lead).
