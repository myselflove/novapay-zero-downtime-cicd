# NovaPay Digital Bank: DevOps Portfolio & Interview Defense Guide
### Authored for: Love Kumar (DevOps & Cloud Engineer)

This document provides a comprehensive roadmap for presenting **NovaPay Digital Bank Zero-Downtime CI/CD Architecture** on your resume, LinkedIn, GitHub, and during technical interviews.

---

## 1. Resume Entry (Copy-Paste Ready)

### Project Title
**NovaPay: Zero-Downtime Banking DevSecOps Pipeline & Regulatory Architecture** | [Live Demo](https://myselflove.github.io/novapay-zero-downtime-cicd) | [GitHub](https://github.com/myselflove/novapay-zero-downtime-cicd)  
*Tech Stack: Kubernetes, Istio Service Mesh, Argo CD, Terraform, AWS EKS, OPA Rego, Docker, GitHub Actions, Flyway, PostgreSQL 16, Python*

### Bullet Points
- **Automated Canonical Pipeline:** Designed and implemented an 8-stage DevSecOps delivery pipeline supporting microservices in Java 21 / Spring Boot 3.5, with hard gates for SAST (SonarCloud), DAST (OWASP ZAP), container scanning (Trivy), and SBOM generation (CycloneDX).
- **Statistical Progressive Canary Delivery:** Engineered automated Blue-Green and Canary progressive delivery using Istio VirtualServices; built a statistical evaluation engine in Python implementing **Welch's t-test** (latency distribution) and **Chi-squared test** (error proportions) within a 95% confidence interval to automatically detect regressions and trigger sub-60s rollbacks.
- **Zero-Downtime Database Schema Evolution:** Designed a 3-stage Expand-Contract PostgreSQL 16 schema evolution pattern via Flyway, utilizing non-blocking batched row backfills with `FOR UPDATE SKIP LOCKED` and concurrent index creation to prevent table locks during peak banking traffic.
- **Policy-as-Code & Regulatory Compliance:** Codified statutory banking directives (**RBI Master Direction 2023 & PCI-DSS v4.0**) using Open Policy Agent (OPA) Rego rules and Kyverno admission controllers, enforcing Indian data residency (`ap-south-1`) and non-root execution.
- **Software Supply Chain Integrity:** Implemented keyless cryptographic container signing using **Sigstore Cosign** backed by GitHub Actions OIDC tokens, validating image provenance and OpenVEX vulnerability waivers prior to cluster deployment.
- **GitOps Continuous Delivery:** Configured Argo CD ApplicationSets with strict TLS across 4 promotion environments (Dev, Staging, Pre-Prod, Production) with automated drift detection and post-deployment smoke verification.

---

## 2. GitHub Profile & Repository Setup

1. **Repository Name:** `novapay-zero-downtime-cicd`
2. **Repository Description:**  
   `Enterprise-grade Zero-Downtime CI/CD Pipeline & Regulatory Compliance Architecture for high-throughput digital banking microservices (RBI & PCI-DSS v4.0 compliant).`
3. **Topics / Tags:**  
   `devops`, `devsecops`, `kubernetes`, `istio`, `argocd`, `zero-downtime`, `terraform`, `opa-rego`, `sigstore-cosign`, `github-actions`, `postgresql`, `flyway`, `dora-metrics`
4. **Key Assets to Highlight in README:**
   - Architecture diagram: `docs/01-pipeline-architecture/diagrams/pipeline-architecture.png`
   - Executive presentation: `evidence/trc-presentation.pdf` (20 slides)
   - Zero-Downtime DB guide: `docs/04-database-migration/database-migration.md`
   - Technical errata report: `ERRATA.md`

---

## 3. Top 10 Technical Interview Questions & Perfect Answers

### Q1: Why did you choose the Expand-Contract pattern for database migrations instead of running standard Flyway migrations?
> **Answer:** In high-volume financial transactional systems (like UPI or IMPS processing thousands of TPS), running a standard `ALTER TABLE ... ADD COLUMN` or altering an existing column acquires an `ACCESS EXCLUSIVE` lock on PostgreSQL. Even a sub-second table lock causes connection queues to spike, exhausting pgBouncer connection pools and triggering cascading gateway timeouts.  
> With the Expand-Contract pattern:
> 1. **Expand:** We add nullable or default columns non-transactionally with `CREATE INDEX CONCURRENTLY`. The existing app V(N-1) and new app V(N) continue running side-by-side.
> 2. **Migrate:** We backfill historical data in throttled micro-batches (e.g., 1,000 rows at a time) using `FOR UPDATE SKIP LOCKED` with brief sleep intervals, ensuring zero transaction lock contention.
> 3. **Contract:** Once all traffic is routed to the new version and old columns are no longer queried, we drop legacy columns safely in a scheduled maintenance window.

---

### Q2: Why use Welch's t-test instead of a fixed percentage threshold (like 'latency > 10%') for canary analysis?
> **Answer:** Fixed heuristic thresholds fail in banking because traffic is inherently diurnal and bursty (e.g., salary day surges, lunchtime payment spikes). A fixed threshold causes high false alarm rates during traffic bursts and fails to detect subtle, statistically significant latency regressions during low-volume overnight windows.  
> **Welch's t-test** is specifically designed for two populations with unequal sample sizes and unequal variances (comparing a 10% canary slice against 90% baseline traffic). By calculating p-values against a 95% confidence interval ($\alpha = 0.05$), we scientifically prove whether a latency regression is a genuine code defect or merely random network jitter.

---

### Q3: How did you implement Policy-as-Code, and why is it important in banking?
> **Answer:** In regulated BFSI organizations under RBI guidelines, compliance cannot be a manual review at the end of the sprint. We codified compliance using **Open Policy Agent (OPA) with Rego v1** and **Kyverno**:
> - **Data Residency:** OPA inspects Terraform plan outputs to assert that all cloud resources (S3, RDS, EKS) are provisioned exclusively in the `ap-south-1` (Mumbai) region, blocking commits that violate data localization laws.
> - **Admission Control:** Kyverno admission controllers verify that pods cannot run as root (`runAsNonRoot: true`) and reject any container image whose cryptographic Sigstore Cosign signature does not originate from our approved GitHub Actions pipeline workflow identity.

---

### Q4: How does keyless signing with Sigstore Cosign work in your CI/CD pipeline?
> **Answer:** Rather than managing long-lived, high-risk private GPG or RSA keys inside GitHub Secrets, we use **Sigstore Cosign keyless signing via OpenID Connect (OIDC)**:
> 1. During the GitHub Actions workflow run, the runner requests an ephemeral cryptographic JWT token from GitHub's OIDC provider.
> 2. Cosign sends this token to Sigstore's Fulcio certificate authority, which issues a short-lived X.509 certificate binding the container digest to the repository and workflow identity (`github.com/myselflove/novapay-zero-downtime-cicd`).
> 3. The signature and transparency log entry (Rekor) are recorded.
> 4. In the deployment stage and at Kubernetes admission (via Kyverno), the cluster verifies the signature against the issuer without needing a shared private key.

---

### Q5: What is your automated rollback strategy, and what are the triggers?
> **Answer:** We implemented a 3-tier rollback taxonomy:
> - **Category A (Automated Instant Rollback, < 60s):** Triggered by machine metrics (HTTP 5xx rate > 1%, p99 latency > 250ms, or Pod CrashLoopBackOff). Prometheus Alertmanager triggers a webhook that resets the Istio `VirtualService` weight to `blue: 100, green: 0` in under 45 seconds without restarting pods.
> - **Category B (Automated Staging Abort, < 15 min):** Triggered during canary progression if Welch's t-test or Chi-squared test detects an anomaly during the bake period.
> - **Category C (Governance / Manual Reversion):** Handled via GitOps by reverting the Git commit in Argo CD.

---

### Q6: What are DORA metrics, and how does your architecture address them?
> **Answer:** DORA (DevOps Research and Assessment) metrics measure engineering delivery velocity and stability:
> 1. **Deployment Frequency:** Increased from fortnightly releases to 4+ deployments/day through automated testing and canary routing.
> 2. **Lead Time for Changes:** Reduced from 14 days to 27 minutes via automated parallel security scanning and container builds.
> 3. **Change Failure Rate:** Lowered from 33% to < 2% using OPA compliance gates, contract tests, and canary bake periods.
> 4. **Mean Time to Recovery (MTTR):** Reduced from 4.5 hours of manual triage to < 60 seconds using Istio automated traffic shifting.

---

### Q7: What is an SBOM, and how do you handle zero-day vulnerabilities in third-party libraries?
> **Answer:** A **Software Bill of Materials (SBOM)** is a formal, machine-readable inventory of all direct and transitive dependencies. In our pipeline:
> 1. The Maven build generates a CycloneDX 1.5 JSON SBOM.
> 2. Trivy scans the SBOM and container filesystem against the NVD database.
> 3. If a CVE is identified, our policy requires either an immediate patch or a machine-readable **OpenVEX (Vulnerability Exploitability eXchange)** waiver demonstrating that the vulnerable code path is not reachable in our runtime, approved by security leadership.

---

### Q8: How did you test and validate this architecture locally without cloud costs?
> **Answer:** We created reproducible local sandbox automation:
> - Local Kubernetes clusters using **Kind (Kubernetes-in-Docker)** with Istio and Helm.
> - PostgreSQL 16 expand-contract migration suite tested against an ephemeral Docker PostgreSQL container.
> - LocalStack integration for validating Terraform AWS provider configs without incurring AWS infrastructure costs.
> - Automated local test harnesses (`run-all-local-gates.ps1` / `.sh`) that execute unit tests, JaCoCo coverage, OPA policy tests, and synthetic canary statistics.

---

## 4. Elevator Pitch (30-Second Summary for HR / Recruiters)
> *"I designed and built NovaPay, a production-grade DevSecOps reference architecture for an RBI-regulated digital bank. It solves transactional downtime during software releases through an 8-stage automated CI/CD pipeline, Istio-based progressive canary traffic routing with statistical regression testing using Welch's t-test, zero-downtime PostgreSQL 16 database migrations using the Expand-Contract pattern, and Policy-as-Code using OPA Rego and Sigstore Cosign supply chain security. It reduces deployment recovery time from hours to under 60 seconds while guaranteeing continuous regulatory compliance."*
