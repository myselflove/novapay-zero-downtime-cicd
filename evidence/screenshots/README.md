# NovaPay Evidence: Tool Configuration & Execution Screenshots Inventory

This directory is reserved for genuine, full-resolution screenshots captured from real hosted toolchains and cloud environments. Per engineering integrity standards, **no synthetic or mockup screenshots are fabricated to populate this folder**.

---

## 1. Current Status: PENDING HOSTED EXECUTION

The repository is currently evaluated in a verified local engineering workspace prior to remote repository provisioning and cloud infrastructure deployment. Consequently, hosted web interface screenshots cannot be captured locally.

---

## 2. Inventory of Required Screenshots & Prerequisite Actions

The following screenshots are required for full submission evidence upon repository transfer and cloud onboarding:

| # | Screenshot Target | Tool / Service | Interface / View to Capture | Exact Prerequisite Action Needed | Status |
| :- | :--- | :--- | :--- | :--- | :-: |
| 1 | **GitHub Actions CI Pipeline Execution** | GitHub Actions | Completed 8-stage run of `NovaPay Production-Grade CI Pipeline` showing green checks | Push repository to GitHub and run workflow | PENDING PUSH |
| 2 | **SonarCloud Quality Gate Dashboard** | SonarQube / SonarCloud | Quality Gate status: 0 Critical, ≤2 High, line coverage breakdown | Configure `SONAR_TOKEN` secret in GitHub repository | PENDING SECRET |
| 3 | **Trivy Container Scan Console** | Trivy Action | GitHub Actions job console showing container vulnerability scan results | Execute Stage 4 on GitHub Actions hosted runner | PENDING RUNNER |
| 4 | **OWASP ZAP Baseline DAST Scan** | OWASP ZAP | ZAP HTML/markdown report showing zero OWASP Top 10 High/Critical findings | Execute Stage 6 against running test container in CI | PENDING RUNNER |
| 5 | **Cosign Keyless Signature Verification** | Sigstore Cosign / Rekor | Rekor transparency log entry or `cosign verify` terminal output | Authorize OIDC container registry publishing (GHCR/ECR) | PENDING OIDC |
| 6 | **ArgoCD Application Dashboard** | ArgoCD Web UI | Tree view of `novapay-staging` and `novapay-production` applications in Synced/Healthy state | Deploy ArgoCD controller to Kubernetes cluster | PENDING CLUSTER |
| 7 | **Istio Service Mesh Traffic Routing** | Kiali / Istio Dashboard | Visual traffic graph showing 90/10 canary split between `blue` and `green` pods | Deploy Istio and Kiali to live Kubernetes cluster | PENDING CLUSTER |
| 8 | **Grafana Real-Time Operations Dashboard** | Grafana | Live dashboard rendering HTTP 5xx rate, p99 latency, and HikariCP connection pool | Import `dashboards/grafana/` JSON to active Grafana server | PENDING GRAFANA |

---

## 3. Local Visual Artifacts Available in Repository

Visual artifacts created as part of the architecture deliverables are available in their dedicated directories:
- **Pipeline Architecture Diagram:** [`docs/01-pipeline-architecture/diagrams/pipeline-architecture.png`](../../docs/01-pipeline-architecture/diagrams/pipeline-architecture.png)
- **Deployment Topology Diagram:** [`docs/02-deployment-strategies/diagrams/deployment-topology.png`](../../docs/02-deployment-strategies/diagrams/deployment-topology.png)
- **Engineering Dashboard Wireframe:** [`dashboards/mockups/engineering-dashboard-wireframe.png`](../../dashboards/mockups/engineering-dashboard-wireframe.png)
- **Management Executive Dashboard Wireframe:** [`dashboards/mockups/management-dashboard-wireframe.png`](../../dashboards/mockups/management-dashboard-wireframe.png)
- **Regulatory Compliance Dashboard Wireframe:** [`dashboards/mockups/regulatory-dashboard-wireframe.png`](../../dashboards/mockups/regulatory-dashboard-wireframe.png)

---

## 4. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Formatting and cataloging required screenshot inventory and local visual artifacts.
* **Engineering Review & Verification:** Verification status and instructions verified by the candidate (Love Kumar).
