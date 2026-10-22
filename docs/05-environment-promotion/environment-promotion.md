# Deliverable 5: Environment Promotion Workflow & Configuration Governance

## 1. Executive Summary & The Four-Environment Model
Regulated digital banks cannot treat environments as ad-hoc server fleets. NovaPay implements a strict **4-Environment Promotion Model** that enforces isolation, progressive data masking, segregation of duties, and automated gating across each boundary.

The foundational principle of NovaPay's delivery model is: **"Same Binary Artifact, Environment-Specific Configuration Overrides."** The exact same container image SHA that is built and tested in Development is promoted through Staging and Pre-Production before admission into Production.

---

## 2. Environment Profiles Matrix

| Environment | Primary Purpose | Data Profile | Access Control (RBAC) | Deployment Trigger |
| :--- | :--- | :--- | :--- | :--- |
| **Development (`dev`)** | Feature development, unit testing, local integration | **Synthetic / Mock Data Only** (Zero real customer data) | All Developers (Read/Write) | Automated on Pull Request merge to `main` |
| **Staging (`staging`)** | Multi-service integration, DAST scanning, performance smoke | **Anonymized Production-Like Data** | Development Team + QA | Automated after all Dev CI gates pass |
| **Pre-Production (`preprod`)** | UAT sign-off, regulatory audit review, load/chaos testing | **Masked Production Data Subset** (PCI-DSS compliant) | QA Leads + Compliance + Lead DBA | Manual approval gate (Tech Lead / QA Lead) |
| **Production (`production`)** | Live customer-facing financial transaction processing | **Real Production Financial Data** | Strictly SRE Leads + Release Manager (Dual Approval) | Dual Segregation-of-Duties Approval (RM + SRE Lead) |

---

## 3. Environment Transition Criteria

```
[ Development ] ──( Gate A: Fully Automated )──> [ Staging ] ──( Gate B: Tech Lead Gate )──> [ Pre-Production ] ──( Gate C: Dual Segregation Gate )──> [ Production ]
```

### Transition 1: Development → Staging (Gate A)
* **Execution:** Fully automated in CI/CD pipeline.
* **Mandatory Criteria:**
  1. 100% unit tests pass with zero failures.
  2. Jacoco line coverage ≥ 80.0% and branch coverage ≥ 70.0%.
  3. SonarQube SAST: 0 Critical vulnerabilities, ≤ 2 High findings.
  4. Trivy container scan: 0 Critical CVEs; SBOM generated.
  5. License check passed: 0 banned copyleft licenses (GPL/AGPL).
  6. Image cryptographically signed via Cosign.

### Transition 2: Staging → Pre-Production (Gate B)
* **Execution:** Semi-automated with single Technical Approval.
* **Mandatory Criteria:**
  1. All consumer-driven contract tests (Pact) pass with 100% compatibility.
  2. OWASP ZAP DAST scan complete with 0 Critical/High findings.
  3. Performance test: p99 latency < 300ms under 2x normal production volume.
  4. Ephemeral database migration test executed cleanly on PostgreSQL 16.
  5. Formal sign-off by **Engineering Tech Lead (Arjun Singh's delegate)**.

### Transition 3: Pre-Production → Production (Gate C)
* **Execution:** Dual Segregation-of-Duties Approval Gate (RBI Chapter III / PCI-DSS Req 6.5).
* **Mandatory Criteria:**
  1. Formal UAT written sign-off from Product Owner.
  2. All 6 automated compliance gates verified passing in CI audit trail.
  3. Pre-flight verification: current time is NOT within a deployment blackout window.
  4. Database migration plan approved by Lead DBA.
  5. Primary on-call SRE engineer confirmed active and briefed.
  6. **Dual Cryptographic Approval:** **Release Manager** AND **SRE Lead** must both approve in GitHub Actions environment gate.

---

## 4. Configuration Management Hierarchy

NovaPay strictly decouples application binaries from environment configuration using a 3-tier Helm hierarchy:

```
[ Base Configuration: values.yaml ]
                │
                ▼
[ Environment Override: values-staging.yaml / values-production.yaml ]
                │
                ▼
[ Dynamic Secrets Injection: HashiCorp Vault / ExternalSecrets ]
```

1. **Base Configuration ([`pipeline/helm/novapay/values.yaml`](../../pipeline/helm/novapay/values.yaml)):**
   Defines common application ports, pod security contexts, resource requests/limits, probe paths, and Istio routing defaults.
2. **Environment Overrides:**
   * [`values-dev.yaml`](../../pipeline/helm/novapay/values-dev.yaml): Minimal replicas (1), Istio disabled, dev mock endpoints.
   * [`values-staging.yaml`](../../pipeline/helm/novapay/values-staging.yaml): 2 replicas, staging test hosts.
   * [`values-preprod.yaml`](../../pipeline/helm/novapay/values-preprod.yaml): 3 replicas, prod-like resource limits.
   * [`values-production.yaml`](../../pipeline/helm/novapay/values-production.yaml): 6 replicas, Multi-AZ spread, HPA enabled, 10% canary traffic split.
3. **Secrets Injection Architecture:**
   * **HashiCorp Vault Integration:** No secrets are stored in Git, Helm values, or plain Kubernetes Secret manifests.
   * Kubernetes External Secrets Operator synchronizes secrets from Vault at runtime.
   * **Automated Rotation Policy:** Database passwords rotate every **90 days**; API keys rotate every **30 days**.

---

## 5. Configuration Drift Detection via ArgoCD
Manual modifications to Kubernetes clusters (e.g., via `kubectl edit`) create severe security and reliability hazards:
* **ArgoCD Continuous Drift Reconciliation:** ArgoCD monitors cluster state every 3 minutes against the Git repository.
* **Self-Healing Enforcement:** If configuration drift is detected, ArgoCD automatically alerts the SRE team and reverts the cluster back to the committed Git baseline (`selfHeal: true`).
* **Audit Trail:** Any out-of-band change attempts trigger a Security Information and Event Management (SIEM) alert.

---

## 6. Cross-Reference & Deliverable Alignment
* Pipeline CI Workflows: See [Deliverable 1: Architecture](../01-pipeline-architecture/architecture.md)
* Compliance Gates: See [Deliverable 3: Compliance Gates](../03-compliance-gates/compliance-gates.md)
* Deployment Runbook: See [Deliverable 7: Runbook](../07-runbook-playbook/runbook-playbook.md)

---

## 7. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Drafting 4-environment promotion criteria, configuration management hierarchy (Helm values inheritance), and segregation of duties approval workflows.
* **Engineering Review & Verification:** Promotion criteria, dual approval RBAC policies, and data masking specifications were reviewed by candidate Love Kumar. Production approval enforcement remains modeled in GitHub Actions configuration pending enterprise hosting.
