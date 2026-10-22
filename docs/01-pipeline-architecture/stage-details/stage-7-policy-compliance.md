# Stage 7: Policy & Compliance Gate Specification

## 1. Stage Overview
* **Stage ID:** `STAGE-07-POLICY-COMPLIANCE`
* **Canonical Role:** Policy-as-Code enforcement against Kubernetes manifests, Terraform IaC, and deployment metadata before production scheduling.
* **Tooling:** Open Policy Agent (OPA) 0.62+, Conftest, Kyverno 1.11+, Sigstore Cosign 2.2+.
* **SLA Target:** < 2 minutes.

## 2. Configuration Parameters
* **Policy Language:** Rego v1.
* **Evaluated Artifacts:** Helm rendered templates (`pipeline/helm/novapay`), Terraform plans (`pipeline/terraform`), Container Cosign signatures.
* **Core Rego Policies Enforced:**
  1. `no-privileged-containers.rego`: Disallows `securityContext.privileged: true`.
  2. `require-resource-limits.rego`: Mandates CPU and Memory requests & limits.
  3. `pci-dss-compliance.rego`: Mandates `runAsNonRoot: true`, `readOnlyRootFilesystem: true`, and dropping capabilities.
  4. `rbi-data-residency.rego`: Verifies workloads are deployed to Indian AWS regions (`ap-south-1`).

## 3. Thresholds & Pass/Fail Criteria
* **Policy Violations:** Strictly **0** (Any denial rule triggered halts deployment).
* **Cosign Signature Verification:** Cryptographic signature must match NovaPay SRE Public Key.
* **Privileged Pods:** Strictly **0**.
* **Root Execution:** Strictly **0**.

## 4. Failure Modes & Remediation
* **Failure: Container Resource Limits Missing**
  * *Root Cause:* Helm `values.yaml` did not specify memory limit for sidecar container.
  * *Remediation:* Add `resources.limits.memory: "256Mi"` in Helm values file.
* **Failure: Image Signature Not Found**
  * *Root Cause:* Container image was built locally and pushed without invoking Cosign sign task.
  * *Remediation:* Sign image via GitHub Actions workflow using pipeline OIDC Cosign task.

## 5. Regulatory Alignment
* **RBI Master Direction Chapter III (Controls & Assurance):** Programmatic verification of change parameters.
* **PCI-DSS v4.0 Requirement 6.4 & 6.5:** Hardened configuration management and segregation of duties.

---

## 6. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Technical stage specification modeling, failure mode trees, and regulatory mapping.
* **Engineering Review & Verification:** All thresholds, configurations, tooling parameters, and remediation procedures were reviewed and verified by the candidate (Love Kumar).
