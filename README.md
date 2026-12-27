# ⚡ NovaPay Digital Bank
### Enterprise Zero-Downtime DevSecOps & Regulatory Architecture
*High-Throughput Digital Banking Reference Platform (RBI Master Direction 2023 & PCI-DSS v4.0 Compliant)*

[![Live Interactive Demo](https://img.shields.io/badge/Live%20Demo-Interactive%20Banking%20Showcase-0070f3?style=for-the-badge&logo=vercel)](https://novapay-zero-downtime-cicd-byfx.vercel.app/)
[![GitHub Actions CI](https://github.com/myselflove/novapay-zero-downtime-cicd/actions/workflows/ci-pipeline.yml/badge.svg)](https://github.com/myselflove/novapay-zero-downtime-cicd/actions/workflows/ci-pipeline.yml)
[![JaCoCo Coverage](https://img.shields.io/badge/JaCoCo%20Coverage-95.3%25%20Line-brightgreen?style=for-the-badge)](app/novapay-backend/)

[![Java 21 LTS](https://img.shields.io/badge/Java-21%20LTS-007396?style=flat-square&logo=openjdk)](app/novapay-backend/)
[![Spring Boot](https://img.shields.io/badge/Spring%20Boot-4.0-6DB33F?style=flat-square&logo=springboot)](app/novapay-backend/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-1.29%2B-326CE5?style=flat-square&logo=kubernetes)](pipeline/helm/novapay/)
[![Istio](https://img.shields.io/badge/Service%20Mesh-Istio%201.21-466BB0?style=flat-square&logo=istio)](pipeline/helm/novapay/)
[![Terraform](https://img.shields.io/badge/IaC-Terraform%201.7%2B-844FBA?style=flat-square&logo=terraform)](pipeline/terraform/)
[![Policy as Code](https://img.shields.io/badge/Policy-OPA%20Rego%20%2B%20Kyverno-blueviolet?style=flat-square)](pipeline/policies/)
[![Cosign Signing](https://img.shields.io/badge/Supply%20Chain-Sigstore%20Cosign%20Keyless-critical?style=flat-square)](pipeline/security/)

---

## 🌟 Recruiter 1-Click Interactive Showcase
> **No setup required!** Try the live interactive banking portal in your browser:  
> 👉 **[Launch Live NovaPay Showcase](https://novapay-zero-downtime-cicd-byfx.vercel.app/)**  
> *(Test simulated UPI/IMPS payments, slide Istio Canary traffic weights, and watch automated sub-60s rollbacks in real time).*

---

## 💡 What Problem Does This Solve?

In scheduled digital commercial banks processing millions of **UPI, IMPS, and NEFT** transactions daily, software deployments traditionally cause high failure rates:
1. **Downtime & Technical Declines:** Database `ALTER TABLE` locks lead to connection pool exhaustion and transaction timeouts.
2. **Manual Bureaucracy:** Quarterly change-approval boards slow down releases to once a fortnight, yet still leave open regulatory non-conformances.
3. **Flaky Rollbacks:** Human operators take hours to detect and triage outages during traffic bursts.

### 🛡️ How NovaPay Solves It:
- **Zero-Downtime Releases:** Multi-version Istio progressive canary routing and Flyway **Expand-Contract** PostgreSQL schema migrations.
- **Automated Regulatory Gates:** Hard-blocking CI checks for SAST (SonarCloud), DAST (OWASP ZAP), container CVEs (Trivy), SBOM (CycloneDX), and data localization (OPA Rego).
- **Machine-Speed Recovery:** Inferential statistical anomaly detection (**Welch's t-test**) triggering automated rollbacks in **< 45 seconds**.

---

## 🚀 Run Locally in 60 Seconds (Offline / Download Mode)

You can run and test NovaPay on your local machine with **zero external dependencies** (uses embedded in-memory database with zero installation required):

### Step 1: Clone the Repository
```bash
git clone https://github.com/myselflove/novapay-zero-downtime-cicd.git
cd novapay-zero-downtime-cicd
```

### Step 2: Start the Banking Microservice
```bash
cd app/novapay-backend

# On Windows:
.\mvnw.cmd spring-boot:run

# On Linux / macOS:
./mvnw spring-boot:run
```

### Step 3: Open in Browser
Visit **`http://localhost:8085/`** in your browser to access the **NovaPay Operations & Payment Cockpit**:
- 💸 **Execute Live Payments:** Process UPI / IMPS transactions with live JSON responses.
- 🌐 **Istio Traffic Visualizer:** Test Blue/Green traffic splitting and canary regression rollback.
- 📊 **Health & Metrics:** Real-time Actuator telemetry and system uptime.

*(To run automated tests: run `.\mvnw.cmd test` — all 13 tests execute with 95.3% JaCoCo coverage).*

---

## 🏗️ Canonical 8-Stage DevSecOps Pipeline

Every commit undergoes strict automated verification across 8 canonical delivery stages:

```
[ Git Push ] 
     │
     ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  1. Source   │ ──>│ 2. Build &   │ ──>│ 3. SAST Code │ ──>│  4. Supply   │
│  Integrity   │    │ Tests (95%)  │    │  SonarCloud  │    │  Chain SBOM  │
└──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
                                                                   │
                                                                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  8. Canary   │ <──│  7. Policy & │ <──│   6. DAST    │ <──│ 5. Contract  │
│  Welch-test  │    │ Cosign Sign  │    │  OWASP ZAP   │    │ MockMvc Test │
└──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
```

| Stage | Name | Tooling | Quality Gate Threshold |
| :---: | :--- | :--- | :--- |
| **1** | **Source Integrity** | Git, GitHub Actions | Commit SHA validation & branch rules |
| **2** | **Build & Test** | Maven, Java 21, JaCoCo | 13/13 unit tests pass; Line $\ge$ 80% (95.3%), Branch $\ge$ 70% |
| **3** | **SAST Analysis** | SonarCloud Scanner | 0 Blocker/Critical bugs; 0 security vulnerabilities |
| **4** | **Supply Chain Security** | Docker Buildx, Trivy, CycloneDX | 0 Critical CVEs; CycloneDX 1.5 SBOM generated; OpenVEX verified |
| **5** | **Contract Testing** | Spring MockMvc, Ephemeral Pods | API schema backwards-compatibility verified |
| **6** | **DAST Security** | OWASP ZAP Baseline | Zero High/Critical security findings on live endpoints |
| **7** | **Policy-as-Code** | Open Policy Agent (OPA), Sigstore | OPA Rego rules pass; Keyless Cosign OIDC image signing |
| **8** | **Canary Verification** | Python, Welch's t-test, Istio | Welch's t-test ($p > 0.05$); Chi-sq error rate $< 0.1\%$ |

---

## 💎 Core Engineering Innovations

### 1. 🔄 Statistical Progressive Canary Delivery (Welch's t-test)
Instead of crude static thresholds (e.g., alert if latency increases 10%), NovaPay implements **Welch's t-test** for unequal population variances and sample sizes:
$$\text{Phase 1 (10\%)} \longrightarrow \text{Phase 2 (25\%)} \longrightarrow \text{Phase 3 (50\%)} \longrightarrow \text{Phase 4 (100\% Production)}$$
- Analyzes latency distributions within a 95% confidence interval ($\alpha = 0.05$).
- If latency regression or error spikes breach SLA, Alertmanager triggers an automated rollback hook in **< 45 seconds** via Istio VirtualServices.

### 2. 🗄️ Zero-Downtime Database Migrations (Expand-Contract)
Eliminates table lock contention during PostgreSQL 16 schema upgrades:
- **Expand (V2.0):** Adds new column non-blocking (`CREATE INDEX CONCURRENTLY`).
- **Migrate (V2.1):** Batched backfill of legacy records in micro-batches (1,000 rows) using `FOR UPDATE SKIP LOCKED` without blocking live payments.
- **Contract (V2.2):** Safely deprecates old columns only after query monitoring confirms zero traffic.

### 3. 🛡️ Policy-as-Code & Supply Chain Security
- **OPA Rego:** Enforces Indian statutory data localization (`ap-south-1`) on all Terraform resources.
- **Kyverno Admission:** Rejects non-root container execution and unverified images at the Kubernetes admission layer.
- **Sigstore Cosign:** Cryptographically signs container digests using ephemeral GitHub OIDC identity—eliminating fragile static API keys.

---

## 📊 DORA Performance Benchmarks

| Metric | Industry Baseline | Legacy Banking | NovaPay Target | Impact |
| :--- | :--- | :--- | :--- | :--- |
| **Deployment Frequency** | Monthly | Fortnightly (14 days) | **4+ Deployments / Day** | **56x Faster Velocity** |
| **Lead Time for Changes** | 1 - 6 Months | 14 Days (336 Hours) | **27 Minutes** | **12x Shorter Cycle** |
| **Change Failure Rate** | 15% - 30% | 33% | **< 2%** | **16x Fewer Incidents** |
| **Mean Time to Recovery (MTTR)**| Days | 4.5 Hours | **< 45 Seconds** | **Automated Recovery** |

---

## 📂 Clean Repository Structure

```text
├── .github/workflows/       # 8-Stage Canonical CI & GitOps CD pipelines
├── app/novapay-backend/     # Java 21 / Spring Boot 3.5 banking microservice
│   ├── src/main/resources/  # App config (Port 8085 & embedded H2 fallback)
│   └── static/              # Interactive Operations Dashboard UI
├── database/migrations/     # PostgreSQL 16 Flyway Expand-Contract SQL scripts
├── pipeline/
│   ├── helm/novapay/        # Helm 3 charts (Deployment, Istio VirtualService, HPA, PDB)
│   ├── terraform/           # Terraform modules (EKS, Aurora RDS, Redis + LocalStack)
│   ├── policies/            # OPA Rego v1 & Kyverno admission controllers
│   └── scripts/             # Welch's t-test canary engine & local test runners
├── dashboards/              # Production Grafana JSON dashboards (4 Golden Signals)
├── runbooks/                # Production deployment runbook & incident playbooks
├── docs/                    # Technical architecture specs & live showcase (index.html)
├── PORTFOLIO_GUIDE.md       # Interview defense guide & resume talking points
└── ERRATA.md                # Forensic engineering analysis & audit report
```

---

## 👤 Author & Architecture Standard

- **Lead DevOps Engineer:** **Love Kumar**
- **Email:** [`myselflovekr@gmail.com`](mailto:myselflovekr@gmail.com)
- **GitHub:** [`@myselflove`](https://github.com/myselflove)
- **Repository:** [`novapay-zero-downtime-cicd`](https://github.com/myselflove/novapay-zero-downtime-cicd)
- **Live Demo:** [`https://novapay-zero-downtime-cicd-byfx.vercel.app/`](https://novapay-zero-downtime-cicd-byfx.vercel.app/)
- **Regulatory Standard:** RBI Master Direction (2023), PCI-DSS v4.0, DORA Elite Tier

---

## 📄 License
This reference architecture is licensed under the [Apache License 2.0](LICENSE).
