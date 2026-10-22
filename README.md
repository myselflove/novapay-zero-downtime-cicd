# NovaPay Digital Bank: Zero-Downtime CI/CD Pipeline Architecture
### Automated Regulatory Compliance Gates (RBI Master Direction 2023 & PCI-DSS v4.0)

[![Build & Test](https://img.shields.io/badge/Build-Passing-238636?style=flat-square&logo=githubactions)](.github/workflows/ci-pipeline.yml)
[![Coverage](https://img.shields.io/badge/JaCoCo%20Line%20Coverage-95.3%25-brightgreen?style=flat-square)](app/novapay-backend/)
[![Coverage](https://img.shields.io/badge/JaCoCo%20Branch%20Coverage-80.0%25-brightgreen?style=flat-square)](app/novapay-backend/)
[![Java](https://img.shields.io/badge/Java-21%20LTS%20Target-007396?style=flat-square&logo=openjdk)](app/novapay-backend/)
[![Spring Boot](https://img.shields.io/badge/Spring%20Boot-3.5.16-6DB33F?style=flat-square&logo=springboot)](app/novapay-backend/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-1.29%2B-326CE5?style=flat-square&logo=kubernetes)](pipeline/helm/novapay/)
[![Terraform](https://img.shields.io/badge/Terraform-1.7%2B-844FBA?style=flat-square&logo=terraform)](pipeline/terraform/)
[![Live Interactive Demo](https://img.shields.io/badge/Live%20Demo-Interactive%20Banking%20Showcase-0070f3?style=flat-square&logo=vercel)](https://myselflove.github.io/novapay-zero-downtime-cicd)

> 🚀 **Recruiter / Live Showcase:** Experience the live interactive portal with real-time UPI payment simulations, Istio canary traffic splitting, and sub-60s automated rollback: **[Launch Live Demo](https://myselflove.github.io/novapay-zero-downtime-cicd)**

---

## 1. Project Overview & Architecture Objectives

NovaPay Digital Bank is a reference implementation of a high-throughput scheduled commercial digital bank operating under Reserve Bank of India (RBI) regulatory oversight. The system models payment operations (UPI, IMPS, NEFT) where service interruptions cause high transactional decline rates.

This project delivers an automated DevSecOps pipeline and runtime deployment architecture designed to achieve zero downtime during application upgrades, enforce regulatory compliance as code, and provide rapid automated recovery from degraded canary states.

### Key Architectural Objectives
- **Zero-Downtime Deployment:** Multi-version traffic routing using Istio VirtualService canary weights, connection draining, and non-blocking database migrations.
- **Automated Compliance Gates:** Hard blocking pipeline verification for SAST, container CVEs, software supply chain (SBOM), dynamic analysis, and Policy-as-Code admission rules.
- **Automated Rollback:** Rule-based and metric-driven automated rollback restoring stable baseline traffic in under 60 seconds upon threshold breach.
- **Target Availability:** Architectural design target of 99.999% availability (five-nines) through multi-AZ clustering, pod disruption budgets, and circuit breaker patterns. *(Note: Five-nines is an architectural design target, not an operational measurement).*

---

## 2. Canonical Pipeline Architecture

The pipeline implements an 8-stage automated delivery sequence:

![NovaPay 8-Stage Canonical Pipeline Architecture](docs/01-pipeline-architecture/diagrams/pipeline-architecture.png)

*Source Draw.io XML definition: [`docs/01-pipeline-architecture/diagrams/pipeline-architecture.drawio`](docs/01-pipeline-architecture/diagrams/pipeline-architecture.drawio).*

---

## 3. Repository Structure & Deliverables Map

The repository layout follows the assessment directory requirements:

```
.
├── .github/workflows/                   # Canonical GitHub Actions discovery directory
│   ├── ci-pipeline.yml                  # Canonical 8-stage verification pipeline
│   ├── cd-staging.yml                   # Automated continuous delivery to staging
│   ├── cd-production.yml                # Gated canary progressive delivery to production
│   ├── reusable-sast.yml                # Reusable SAST workflow
│   └── reusable-container-scan.yml      # Reusable container and SBOM scan workflow
├── README.md                            # Architecture overview, verification guide, and navigation
├── ERRATA.md                            # Analysis of deliberate assessment errors and corrections
├── docs/                                # Technical design specifications (Deliverables 1-8)
│   ├── 01-pipeline-architecture/        # Deliverable 1: 8-stage pipeline specification and diagram
│   ├── 02-deployment-strategies/        # Deliverable 2: Blue-green, canary, and statistical routing
│   ├── 03-compliance-gates/             # Deliverable 3: Automated compliance gates and RBI mapping
│   ├── 04-database-migration/           # Deliverable 4: Expand-contract zero-downtime database strategy
│   ├── 05-environment-promotion/        # Deliverable 5: 4-environment promotion and config hierarchy
│   ├── 06-rollback-specification/       # Deliverable 6: Rollback trigger taxonomy (Categories A/B/C)
│   ├── 07-runbook-playbook/             # Deliverable 7: Production runbook and Friday 5 PM incident post-mortem
│   └── 08-observability/                # Deliverable 8: Observability architecture and DORA metrics
├── pipeline/                            # Infrastructure and policy definitions
│   ├── helm/novapay/                    # Helm 3 chart templates (Deployment, Service, Istio, HPA, PDB)
│   ├── terraform/                       # Terraform modules (EKS, Aurora RDS PostgreSQL, Redis)
│   ├── policies/                        # OPA Rego v1 and Kyverno admission policies
│   │   ├── opa/                         # OPA Rego policies and unit tests
│   │   ├── kyverno/                     # Kyverno admission controller policies
│   │   └── alerting-rules.yaml          # Prometheus Alertmanager production rules
│   └── scripts/                         # Verification and automation scripts
│       ├── check-coverage.sh            # JaCoCo coverage gate validator
│       ├── synthetic-canary-test.sh     # Statistical canary evaluation runner
│       ├── synthetic-canary-test.py     # Welch's t-test and Chi-squared calculation engine
│       ├── generate-sbom.sh             # CycloneDX SBOM generation script
│       ├── verify-rollback.sh           # Rollback verification simulation script
│       └── validate-gates.py            # Compliance audit trail schema generator
├── dashboards/                          # Observability dashboards
│   ├── grafana/                         # Production Grafana dashboard JSON exports
│   └── mockups/                         # Dashboard visual wireframe mockups (PNG)
├── database/migrations/                 # Flyway PostgreSQL zero-downtime migration scripts
│   ├── V1.0__baseline_schema.sql        # Baseline accounts, customer profiles, and audit log
│   ├── V2.0__expand_add_encrypted_email.sql # EXPAND: Add encrypted column non-transactionally
│   ├── V2.1__migrate_backfill_encrypted_email.sql # MIGRATE: Throttled batch backfill procedure
│   └── V2.2__contract_drop_legacy_email.sql # CONTRACT: Drop legacy plaintext email column
├── app/novapay-backend/                 # Runnable Java reference banking microservice
│   ├── pom.xml                          # Maven build definition with JaCoCo verification
│   ├── Dockerfile                       # Multi-stage container definition with unprivileged UID 10001
│   └── src/                             # REST APIs, Actuator, JPA entities, and unit/integration tests
├── runbooks/                            # Production runbooks and incident playbooks
│   ├── deployment-runbook.md            # Production deployment runbook with out-of-band kill-switch
│   └── incident-playbook.md             # Incident triage playbook, SEV levels, and communication
└── evidence/                            # Assessment deliverables and reflections
    ├── requirements-traceability-matrix.md # Comprehensive requirement traceability matrix
    ├── self-assessment.md               # Deliverable self-assessment with evidence links
    ├── reflections.md                   # 5 engineering reflections (200-400 words each)
    ├── security-exception-request.md    # Formal BFSI security waiver and OpenVEX mapping
    └── trc-presentation.pdf             # 20-slide executive TRC presentation (PDF)
```

---

## 4. DORA Benchmarks & Velocity Modeling

The following table contrasts legacy performance with the pipeline's architectural targets:

| Metric | Industry Baseline | Legacy NovaPay | Target Architecture Objective | Classification |
| :--- | :--- | :--- | :--- | :--- |
| **Deployment Frequency** | Monthly | Fortnightly (14 days) | **4+ Deployments / Day** | Design Target |
| **Lead Time for Changes** | 1 - 6 Months | 14 Days (336 Hours) | **27 Minutes** | Modeled Pipeline Target |
| **Change Failure Rate** | 15% - 30% | 33% | **< 2%** | Design Target |
| **Mean Time to Recovery (MTTR)** | Days | 4.5 Hours | **< 2 Minutes** | Modeled Target (< 60s automated) |
| **Availability SLA Target** | 99.5% | 99.1% | **99.999% (Five-Nines)** | Architectural Design Objective |
| **Rollback Execution Time** | Hours (Manual) | 4.5 Hours | **< 45 Seconds** | Simulated Scenario Target |

*Note: The target values above represent architectural modeling benchmarks and simulated drill scenarios. They do not represent measurements from a running production environment.*

---

## 5. Technology Stack Summary

| Layer | Component | Version | Verification State |
| :--- | :--- | :--- | :--- |
| **Application Runtime** | OpenJDK (Eclipse Temurin) | Java 21 LTS Target (Host JDK 23) | **PASS** (13 tests pass, 95.3% line coverage) |
| **Microservice Framework** | Spring Boot | 3.5.16 (Tomcat 10.1.61) | **PASS** (REST endpoints, JPA, Actuator) |
| **Build & Quality Tool** | Apache Maven Wrapper | 3.5.16 (Maven 3.9.9) | **PASS** (Portable wrapper, zero local paths) |
| **Policy-as-Code** | Open Policy Agent (OPA) | 1.21.2 | **PASS** (4 unit tests pass in Rego) |
| **Infrastructure as Code** | HashiCorp Terraform | 1.16.4 | **PASS** (terraform fmt and validate passed across 4 environments) |
| **Container Packaging** | Helm 3 | 4.3.0 | **PASS** (helm lint and template render passed for all envs) |
| **Container Engine** | Docker Desktop | 29.8.2 | **PASS** (Local image build + PG16 migration container verified) |
| **Service Mesh & Ingress** | Istio VirtualService / DR | 1.21+ | **PASS (MANIFESTS)** (Traffic split & rollback manifests verified) |
| **GitOps Orchestration** | Argo CD | 2.10+ | **PASS (MANIFESTS)** (Private repo Application manifests verified) |
| **Database Migration** | PostgreSQL 16 / Flyway | 16-alpine | **PASS** (100% verified on PostgreSQL 16 container) |

---

## 6. Local Verification Quickstart

All verification commands can be executed directly in the repository workspace:

### 1. Compile & Test Reference Application
```bash
cd app/novapay-backend
./mvnw clean test
```
*Executes unit and MockMvc integration tests. Generates JaCoCo coverage report in `target/site/jacoco/`.*

### 2. Verify JaCoCo Coverage Thresholds
```bash
bash pipeline/scripts/check-coverage.sh --min-line 80 --min-branch 70
```
*Parses JaCoCo output and asserts line coverage >= 80% and branch coverage >= 70%.*

### 3. Run OPA Rego Policy Unit Tests
```bash
~/.tools/opa test pipeline/policies/opa/*.rego -v
```
*Executes unit tests verifying PCI-DSS vulnerability gates and RBI data residency restrictions.*

### 4. Run Synthetic Canary Statistical Analysis
```bash
bash pipeline/scripts/synthetic-canary-test.sh
```
*Executes Welch's t-test and Chi-squared calculations on sample canary metrics.*

### 5. Validate Terraform Infrastructure Configuration
```bash
terraform fmt -check -recursive pipeline/terraform/
terraform -chdir=pipeline/terraform validate
```

### 6. Lint and Render Helm Chart
```bash
helm lint pipeline/helm/novapay
helm template novapay-release pipeline/helm/novapay
```

---

## 7. Project Metadata & Author

- **Author / Lead Engineer:** **Love Kumar**
- **Email:** [`myselflovekr@gmail.com`](mailto:myselflovekr@gmail.com)
- **GitHub:** [`https://github.com/myselflove`](https://github.com/myselflove)
- **Repository:** [`https://github.com/myselflove/novapay-zero-downtime-cicd`](https://github.com/myselflove/novapay-zero-downtime-cicd)
- **Architecture Standard:** RBI Master Direction (2023), PCI-DSS v4.0, DORA Elite Benchmarks

---

## 8. License & Reference Architecture Attribution

This project is licensed under the Apache License 2.0. Designed as an institutional-grade reference architecture for Zero-Downtime Continuous Delivery and Automated Regulatory Compliance in regulated financial services.
