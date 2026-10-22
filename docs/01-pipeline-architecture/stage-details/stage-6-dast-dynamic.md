# Stage 6: Dynamic Analysis & DAST Security Specification

## 1. Stage Overview
* **Stage ID:** `STAGE-06-DAST-SECURITY`
* **Canonical Role:** Dynamic Application Security Testing against live ephemeral endpoints to identify runtime vulnerabilities and OWASP Top 10 exploits.
* **Tooling:** OWASP ZAP (ZED Attack Proxy) 2.14+, Postman / Newman test collections.
* **SLA Target:** < 5 minutes.

## 2. Configuration Parameters
* **Scanning Mode:** Authenticated Active & Passive Scan.
* **Context Definition:** Ingests OpenAPI 3.0 / Swagger definition from Spring Boot Actuator (`/v3/api-docs`).
* **Authentication Method:** OAuth2 Client Credentials / Bearer JWT token dynamically generated in test harness.
* **Scan Rulesets:** OWASP Top 10 API Security Risks (BOLA, Broken Function Level Authorization, SSRF, Injection).

## 3. Thresholds & Pass/Fail Criteria
* **Critical Findings (OWASP Top 10):** Strictly **0** (Immediate pipeline block).
* **High Findings:** Strictly **0** (Pipeline block).
* **Medium Findings:** **≤ 3** (Requires documented remediation ticket).
* **Missing HTTP Security Headers:** Strictly **0** (Mandatory `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `Content-Security-Policy`).

## 4. Failure Modes & Remediation
* **Failure: Broken Object Level Authorization (BOLA)**
  * *Root Cause:* Endpoint `/api/v1/accounts/{accountNumber}` allows querying another customer's balance without ownership verification.
  * *Remediation:* Enforce Spring Security `@PreAuthorize("hasRole('ADMIN') or #accountNumber == authentication.principal.accountNumber")`.
* **Failure: Missing HSTS Header**
  * *Root Cause:* Gateway or ingress failed to inject `Strict-Transport-Security`.
  * *Remediation:* Configure Istio VirtualService response headers to include `max-age=31536000; includeSubDomains`.

## 5. Regulatory Alignment
* **PCI-DSS v4.0 Requirement 6.4:** Public-facing web application protection against runtime attacks.
* **CERT-In Vulnerability Advisory Framework:** Automated identification of exploitable web endpoints.

---

## 6. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Technical stage specification modeling, failure mode trees, and regulatory mapping.
* **Engineering Review & Verification:** All thresholds, configurations, tooling parameters, and remediation procedures were reviewed and verified by the candidate (Love Kumar).
