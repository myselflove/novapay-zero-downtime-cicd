# Stage 3: Static Analysis & SAST Quality Gate Specification

## 1. Stage Overview
* **Stage ID:** `STAGE-03-SAST-QUALITY`
* **Canonical Role:** Static Application Security Testing, cryptographic practice enforcement, code smell detection, and technical debt analysis.
* **Tooling:** SonarQube Enterprise / SonarCloud, Semgrep Banking Ruleset.
* **SLA Target:** < 3 minutes.

## 2. Configuration Parameters
* **Quality Profile:** `NovaPay Banking Hardened Profile v2`.
* **Custom Security Rules:**
  * Strict prohibition of plaintext logging for Card Numbers, CVVs, Passwords, and Customer Emails (PCI-DSS CDE).
  * Enforce cryptographic randomness: ban `java.util.Random`, require `java.security.SecureRandom`.
  * Ban raw SQL string concatenation; enforce Hibernate parameterized queries.
  * Enforce TLS 1.3 / strict HTTPS on outbound HTTP clients (`RestClient`, `WebClient`).

## 3. Thresholds & Pass/Fail Criteria
* **Critical Vulnerabilities:** Strictly **0** (Hard pipeline blocking condition).
* **High Vulnerabilities:** Maximum **≤ 2** (Any High finding requires CISO approval within 24h).
* **Security Hotspots Reviewed:** Minimum **100%**.
* **Technical Debt Ratio on New Code:** **≤ 5.0%**.
* **Duplicated Lines Density:** **< 3.0%**.

## 4. Failure Modes & Remediation
* **Failure: Critical Security Vulnerability (e.g. Unmasked PII in Logger)**
  * *Root Cause:* Developer logged incoming `PaymentRequest` containing sensitive account data.
  * *Remediation:* Mask account details using NovaPay Masking Utility before logging (`AccountMasker.mask(accountNumber)`).
* **Failure: Technical Debt Ratio > 5%**
  * *Root Cause:* High cyclomatic complexity or code duplication in payment routing logic.
  * *Remediation:* Refactor complex methods into smaller strategy classes.

## 5. Regulatory Alignment
* **PCI-DSS v4.0 Requirement 6.2.4:** Automated code review for common software vulnerabilities.
* **RBI Master Direction Chapter V:** Automated application vulnerability assessment.

---

## 6. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Technical stage specification modeling, failure mode trees, and regulatory mapping.
* **Engineering Review & Verification:** All thresholds, configurations, tooling parameters, and remediation procedures were reviewed and verified by the candidate (Love Kumar).
