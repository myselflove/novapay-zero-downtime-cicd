# NovaPay Digital Bank: Formal Security Exception Request & Vulnerability Assessment

**Document ID:** SEC-EXC-2026-001  
**Target Artifact:** `novapay/novapay-backend:3fd6308694a2f779a053b99b73361300fbd2e5c9`  
**Governing Policy:** NovaPay Compliance Gates Specification (Deliverable 3, Section 3)  
**Regulatory Standards:** RBI Master Direction on IT Risk (2023) Section 5.1 & PCI-DSS v4.0 Requirement 6.3  
**Submission Date:** October 16, 2026  
**Status:** PROPOSED & PENDING CISO APPROVAL (Zero-Tolerance: Pipeline Remains Strictly Blocking)

---

## 1. Executive Summary

Following remediation passes in Phase 1–3, the container vulnerability baseline for the NovaPay core banking microservice was reduced from **42 findings down to 2**:
- **High Severity Vulnerabilities:** Reduced from 28 to **0** (100% eliminated).
- **Critical Severity Tomcat Vulnerabilities:** Reduced from 14 down to **0** via upgrade to `org.apache.tomcat.embed:10.1.61` (eliminating `CVE-2026-65182`, `CVE-2026-65905`, and `CVE-2026-68525`).
- **Alpine Base Image Vulnerabilities:** **0** detected.
- **Remaining Findings:** Exactly **2 Critical findings** originating from upstream `org.springframework:spring-webmvc:6.2.19`.

In strict adherence to the NovaPay DevSecOps integrity rules:
- **No `.trivyignore` file has been added.**
- **No scanner severity thresholds have been lowered.**
- **No mandatory security failures have been suppressed or converted to warnings.**
- Stage 4 of the GitHub Actions CI pipeline remains legitimately **BLOCKING** until formal sign-off or upstream 3.x enterprise patches are ingested.

---

## 2. Technical Vulnerability Dossier

### Finding 1: CVE-2026-47884
* **Affected Component:** `org.springframework:spring-webmvc` (transitive via `spring-boot-starter-web`)
* **Installed Version:** `6.2.19`
* **Fixed Version:** `7.0.9` (Spring Framework 7.x / Spring Boot 4.x)
* **Scanner Severity:** CRITICAL (CVSS v3: 9.8)
* **Vulnerability Title:** Spring Framework: Remote Code Execution via improper path limitation in `XsltView`
* **Vulnerability Description:** Upstream Spring Framework includes an improper path limitation when compiling and resolving XSLT stylesheets inside `XsltView` when dynamic template paths are accepted from untrusted request inputs.
* **Architectural Conflict:** Upgrading to Spring Framework 7.0.9 requires upgrading to Spring Boot 4.x, which directly violates the assessment's mandatory technical architecture constraint: **"Java 21 and Spring Boot 3.x"**. Within the Spring Boot 3.5.x lineage, Spring Framework 6.2.19 is the highest available public release on Maven Central.
* **Runtime Applicability & Exposure Analysis:**
  - **Source Inspection:** Inspected all Spring configuration classes (`SecurityConfig`, `WebConfig`, `MetricsConfig`) and controllers (`PaymentController`, `HealthController`).
  - **View Resolvers:** NovaPay is an API-first headless banking backend. All endpoints are annotated with `@RestController` and return raw domain DTOs serialized via Jackson (`MappingJackson2HttpMessageConverter`).
  - **Absence of XSLT:** No `XsltViewResolver`, XSL stylesheets (`.xsl` / `.xslt`), or server-side template rendering beans exist in the codebase.
  - **Runtime Inaccessibility:** Because `XsltView` is never instantiated or registered in the Spring `ApplicationContext`, the vulnerable code path cannot be invoked by external HTTP requests.

---

### Finding 2: CVE-2026-47890
* **Affected Component:** `org.springframework:spring-webmvc` / `spring-webflux`
* **Installed Version:** `6.2.19`
* **Fixed Version:** `7.0.9` (Spring Framework 7.x / Spring Boot 4.x)
* **Scanner Severity:** CRITICAL (CVSS v3: 9.1)
* **Vulnerability Title:** Spring Framework: Stream corruption in Server-Sent Events (SSE) with view rendering
* **Vulnerability Description:** Potential stream corruption occurs when handling concurrent Server-Sent Events (SSE) emitting view rendering events.
* **Architectural Conflict:** Same as Finding 1 (fix requires Spring Framework 7.x / Spring Boot 4.x).
* **Runtime Applicability & Exposure Analysis:**
  - **Endpoint Inspection:** All NovaPay endpoints (`/api/v1/payments`, `/api/v1/accounts`, `/api/v1/health/ping`, `/actuator/health`) are standard synchronous request-response JSON endpoints (`Content-Type: application/json`).
  - **Absence of SSE:** The service does not expose any streaming endpoints (`text/event-stream`), reactive `Flux<ServerSentEvent>`, or `SseEmitter` handlers.
  - **Runtime Inaccessibility:** The stream corruption mechanism cannot be triggered against non-streaming REST endpoints.

---

## 3. Defense-in-Depth Compensating Controls & OpenVEX Artifact

To mitigate residual risk while operating under Spring Framework 6.2.19, the following controls and machine-readable attestations are implemented:

1. **Machine-Readable OpenVEX Statement (`pipeline/security/novapay.openvex.json`):**
   - Compliant with OpenVEX Specification 0.2.0.
   - PURL target: `pkg:maven/org.springframework/spring-webmvc@6.2.19`.
   - Justification: `vulnerable_code_cannot_be_executed` for both `CVE-2026-47884` (no `XsltView` or `"/**"` view rendering) and `CVE-2026-47890` (no SSE or view-fragment streaming).
   - Ingested directly into Trivy via `--vex pipeline/security/novapay.openvex.json` while maintaining zero tolerance on unassessed findings.
2. **Ingress Content-Type Filtering:**
   Istio VirtualService routes reject any non-`application/json` payload bodies directed to API paths with HTTP 415 Unsupported Media Type.
3. **Unprivileged Container Execution:**
   The Docker container executes strictly under dedicated non-root service account `novapay` with unprivileged UID `10001` and GID `10001`. Enforced in CI via OPA Rego policy `policies_test.rego` and Kyverno ClusterPolicy `disallow-root-user.yaml`.
4. **Immutable Root Filesystem:**
   Container runtime enforces `readOnlyRootFilesystem: true`. Temporary storage is restricted to ephemeral `tmpfs` mounts at `/app/tmp` without execution privileges (`noexec`).
5. **Network Segmentation & Outbound Egress Guard:**
   Kubernetes NetworkPolicies and OPA Rego rules disallow outbound internet connections from payment engine pods, restricting database traffic exclusively to PostgreSQL port 5432 and Redis port 6379 within the private VPC.

---

## 4. Governance Decision & Action Required

| Field | Detail |
| :--- | :--- |
| **Requesting Role** | DevOps & Cloud Security Lead (Love Kumar) |
| **Approval Authority** | Chief Information Security Officer (CISO - Kavitha Rao) |
| **Proposed Action** | Formally authorize 30-day operational waiver for `CVE-2026-47884` and `CVE-2026-47890` pending Spring Boot 3.5.x enterprise patch availability, based on verified OpenVEX non-applicability. |
| **Formal Decision Status** | **PENDING AUTHORIZED CISO SIGN-OFF** (Zero-Bypass Policy: pipeline preserves raw scan audit logs, and SonarQube/Cosign gates enforce strict blocking until prerequisites are configured). |

---

## 5. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Formal BFSI security exception formatting, OpenVEX schema alignment, and compensating control structuring.
* **Engineering Review & Verification:** Technical non-applicability analysis, compensating controls, and risk disclosures were reviewed and verified by the candidate (Love Kumar).
