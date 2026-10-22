# Deliverable 3: Automated Compliance Gate Specifications & Regulatory Mapping

## 1. Executive Summary & Policy-as-Code Framework
In traditional banking architectures, compliance is enforced through manual checklists reviewed days or weeks after code is written. This approach led to NovaPay's **17 outstanding RBI audit non-conformances**.

In the modern NovaPay architecture, compliance is codified into the CI/CD pipeline as automated, blocking quality gates. Every release artifact must satisfy six hard compliance gates before admission into production.

---

## 2. Gate Matrix & Numeric Thresholds

| Gate ID | Domain | Scanning Tool | Numeric Pass/Fail Threshold | Regulatory Mapping | Failure Remediation SLA |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GATE-01** | **SAST Code Quality** | SonarQube 10.4 | **0 Critical**, **≤ 2 High**, **≥ 80%** Line Coverage, **≤ 5%** Tech Debt | PCI-DSS v4.0 Req 6.2<br>RBI MD Chap V | Block build; fix in PR within 24h |
| **GATE-02** | **Container Security** | Trivy 0.50 | **0 Critical CVEs**, **0 High CVEs** (CVSS > 8.0 with fix available) | PCI-DSS v4.0 Req 6.3<br>RBI MD Chap V | Upgrade package / base image |
| **GATE-03** | **Open Source License** | FOSSA / Syft | **0 Banned Licenses** (GPL-2.0, GPL-3.0, AGPL-3.0, SSPL prohibited) | RBI MD Chap IV & VII (Third-Party Risk) | Replace with MIT / Apache-2.0 |
| **GATE-04** | **DAST Dynamic API** | OWASP ZAP 2.14 | **0 OWASP Top 10 Critical/High**, **0 Missing Security Headers** | PCI-DSS v4.0 Req 6.4 | Enforce auth check / HSTS header |
| **GATE-05** | **Kubernetes Policy** | OPA Gatekeeper | **0 Privileged Pods**, **0 Root Users**, **100% Resource Limits Set** | PCI-DSS v4.0 Req 6.4<br>CIS K8s Benchmark | Update Helm values securityContext |
| **GATE-06** | **Supply Chain & Signing** | Sigstore Cosign | **100% Verified Cosign Keyless Signatures**, Valid SBOM | SLSA Level 3<br>RBI MD Chap III | Re-sign artifact via CI OIDC |

---

## 3. Formal Exception & Risk Acceptance Workflow

When a compliance gate blocks a release due to an unfixable zero-day dependency or false positive, the team must execute the **Formal Exception Workflow**:

```
[ Gate Blocks Build ] ──> [ Exception Request Filed in Jira ] ──> [ Security Assessment by SecOps ]
                                                                                   │
┌──────────────────────────────────────────────────────────────────────────────────┘
▼
[ CISO Approval Required ] ──> [ Time-Bound Exception Token Issued ] ──> [ Auto-Expiry (Max 72h) ]
```

### Governance Rules for Exceptions
1. **Approval Authority:**
   * Critical Vulnerability / Regulatory Policy: Strictly requires **CISO (Kavitha Rao)** approval.
   * High Vulnerability / Tech Debt: Requires **Head of Information Security** or **VP Engineering**.
2. **Time-Bound Validity:**
   * Maximum exception duration is **72 hours** for High CVEs.
   * Maximum exception duration is **24 hours** for Critical CVEs (emergency hotfix path only).
3. **Automated Expiry:**
   * Exception tokens are stored in Vault with explicit TTLs.
   * When TTL expires, the CI/CD pipeline immediately resumes blocking subsequent builds until permanently patched.
4. **Audit Trail Recording:**
   * Every exception requires a signed justification form registered in the immutable audit log.

---

## 4. Structured Audit Trail Format (JSON Schema)

Every compliance evaluation produces an immutable, machine-readable JSON audit record registered to the security data lake, satisfying **RBI Master Direction Chapter III (Audit Trails)** and **PCI-DSS Requirement 10.2**.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "NovaPayComplianceAuditRecord",
  "type": "object",
  "required": [
    "audit_event_id",
    "timestamp",
    "git_commit_sha",
    "pipeline_run_id",
    "evaluated_by",
    "overall_status",
    "gates"
  ],
  "properties": {
    "audit_event_id": { "type": "string", "format": "uuid" },
    "timestamp": { "type": "string", "format": "date-time" },
    "git_commit_sha": { "type": "string", "pattern": "^[0-9a-f]{40}$" },
    "pipeline_run_id": { "type": "string" },
    "evaluated_by": { "type": "string" },
    "overall_status": { "type": "string", "enum": ["APPROVED", "REJECTED", "EXCEPTION_GRANTED"] },
    "regulatory_frameworks": {
      "type": "array",
      "items": { "type": "string" }
    },
    "gates": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["gate_id", "status", "threshold_met"],
        "properties": {
          "gate_id": { "type": "string" },
          "tool": { "type": "string" },
          "critical_findings": { "type": "integer" },
          "high_findings": { "type": "integer" },
          "status": { "type": "string", "enum": ["PASSED", "FAILED", "WAIVED"] },
          "threshold_met": { "type": "boolean" }
        }
      }
    }
  }
}
```

---

## 5. Explicit Statutory Clause-by-Clause Regulatory Mapping

The automated pipeline and Kubernetes runtime enforce specific regulatory mandates codified as automated tests:

### A. Reserve Bank of India (RBI) Master Direction on IT Governance (2023)
| RBI Clause | Legal Requirement | NovaPay Automated Pipeline Enforcement Mechanism | Verification Evidence |
| :--- | :--- | :--- | :--- |
| **Section 4.2** | IT Strategy Committee & Architecture Oversight | Architectural baseline and risk review formally codified; TRC approval required for major topology changes. | [`evidence/trc-presentation.pdf`](../../evidence/trc-presentation.pdf) |
| **Section 4.3** | IT Steering Committee Review & Approvals | Multi-stakeholder sign-off on release governance and disaster recovery drills. | [`docs/01-pipeline-architecture/architecture.md`](../01-pipeline-architecture/architecture.md) |
| **Section 5.1** | Segregation of Duties (SoD) | Developers strictly prohibited from deploying to production. Deployments driven exclusively via GitOps controller. | [`.github/workflows/cd-production.yml`](../../.github/workflows/cd-production.yml) |
| **Section 5.4** | Privileged Access Management (PAM) | Zero persistent SSH or kubectl admin credentials; temporary, audited OIDC short-lived IAM credentials. | [`pipeline/terraform/main.tf`](../../pipeline/terraform/main.tf) |
| **Section 6.1** | Continuous Security Testing (SAST/DAST) | Automated blocking SonarCloud (Stage 3) and OWASP ZAP (Stage 6) executing against every build commit. | [`.github/workflows/ci-pipeline.yml`](../../.github/workflows/ci-pipeline.yml) |
| **Section 6.3** | Cyber Crisis Management Plan (CCMP) | Formal SEV-1 incident response playbook with simulated Friday 5:07 PM recovery and automated rollback. | [`runbooks/incident-playbook.md`](../../runbooks/incident-playbook.md) |
| **Section 7.2** | Data Residency & Sovereignty | Enforces that all persistent data stores reside strictly within Indian territory (AWS `ap-south-1` Mumbai). | [`pipeline/policies/opa/rbi-data-residency.rego`](../../pipeline/policies/opa/rbi-data-residency.rego) |

### B. PCI-DSS v4.0 Cloud Banking Security Controls
| PCI-DSS Req | Standard Requirement Description | NovaPay Codified Pipeline Implementation | Gate ID |
| :--- | :--- | :--- | :--- |
| **Req 6.2** | Bespoke software developed securely based on industry standards | Automated SonarCloud quality gate enforcing OWASP Top 10 zero critical vulnerabilities. | **GATE-01** |
| **Req 6.3** | Security vulnerabilities are identified and remediated | Trivy vulnerability scanner blocking builds on 0 Critical and 0 High CVEs (CVSS > 8.0). | **GATE-02** |
| **Req 6.4** | Public-facing web applications are protected against attacks | Dynamic Application Security Testing (DAST) via OWASP ZAP baseline API scan in CI Stage 6. | **GATE-04** |
| **Req 6.5** | Changes to all system components in production are managed | Declarative GitOps via Argo CD, eliminating manual production changes and configuration drift. | **GATE-05** |
| **Req 10.2** | Automated audit trails created for all system components | Machine-readable JSON compliance audit trail schema emitted for every build and deployment. | **AUDIT-01** |
| **Req 11.3** | Internal and external vulnerability scans are regularly performed | Automated container base image and Maven dependency vulnerability scanning in CI Stage 4. | **GATE-02** |
| **Req 11.4** | External and internal penetration testing regularly performed | Periodic penetration testing schedule integrated with DAST automated regression suite. | **GATE-04** |
| **Req 12.6** | Security awareness and formal exception management | Formal CISO exception request workflow with maximum 72-hour time-to-live and OpenVEX recording. | **EXCEPTION-01** |

---

## 6. Sample OPA Rego Policies in NovaPay
NovaPay implements Open Policy Agent (OPA) policies validating Kubernetes and Terraform artifacts before deployment:
* **Privileged Container Prevention:** [`pipeline/policies/opa/no-privileged-containers.rego`](../../pipeline/policies/opa/no-privileged-containers.rego)
* **Resource Limits Enforcement:** [`pipeline/policies/opa/require-resource-limits.rego`](../../pipeline/policies/opa/require-resource-limits.rego)
* **PCI-DSS Runtime Hardening:** [`pipeline/policies/opa/pci-dss-compliance.rego`](../../pipeline/policies/opa/pci-dss-compliance.rego)
* **RBI Data Residency (Mumbai `ap-south-1`):** [`pipeline/policies/opa/rbi-data-residency.rego`](../../pipeline/policies/opa/rbi-data-residency.rego)

---

## 6. Cross-Reference & Deliverable Alignment
* Pipeline CI Integration: See [Deliverable 1: Architecture](../01-pipeline-architecture/architecture.md)
* Deployment Promotion Criteria: See [Deliverable 5: Environment Promotion](../05-environment-promotion/environment-promotion.md)
* Compliance Dashboard: See [Deliverable 8: Observability](../08-observability/observability.md)

---

## 7. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Formatting regulatory compliance matrices, mapping RBI Master Direction clauses and PCI-DSS v4.0 requirements, and generating audit record JSON schemas.
* **Engineering Review & Verification:** Regulatory mappings, numeric gate thresholds, and OPA Rego rules were independently reviewed and validated with automated local tests by candidate Love Kumar.
