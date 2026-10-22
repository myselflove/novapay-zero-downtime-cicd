# Stage 4: Container Security, Dependency Scanning & SBOM Attestation

## 1. Stage Overview
* **Stage ID:** `STAGE-04-CONTAINER-SECURITY`
* **Canonical Role:** Scanning container images for CVEs, generating software bills of materials (SBOM), and checking license compliance.
* **Tooling:** Aqua Security Trivy 0.50+, Anchore Syft 1.2+, Cosign 2.2+.
* **SLA Target:** < 3 minutes.

## 2. Configuration Parameters
* **Base Image Standard:** `eclipse-temurin:21-jre-alpine` (Minimal attack surface, zero shell utilities in distroless runtime).
* **Scanning Severity Target:** `CRITICAL, HIGH`.
* **Vulnerability Databases:** NVD (National Vulnerability Database), GitHub Advisory Database, Alpine SecDB.
* **SBOM Specifications:** CycloneDX v1.5 JSON and SPDX 2.3 formats.

## 3. Thresholds & Pass/Fail Criteria
* **Critical CVEs:** Strictly **0** (Immediate pipeline halt).
* **High CVEs (CVSS > 8.0):** Strictly **0** if an official vendor fix is available.
* **Prohibited Open Source Licenses:** **0** instances of GPL-2.0, GPL-3.0, AGPL-3.0, SSPL (strictly incompatible with proprietary banking IP).
* **Unsigned Base Images:** Forbidden; base image must originate from verified official Docker Hub / ECR registries.

## 4. Failure Modes & Remediation
* **Failure: Critical CVE Found in Third-Party Dependency**
  * *Root Cause:* Transitive dependency contains known vulnerability.
  * *Remediation:* Bump library version in `pom.xml` or add explicit exclusion and dependency override.
* **Failure: GPL-3.0 License Detected**
  * *Root Cause:* Developer included copyleft library.
  * *Remediation:* Replace library with an Apache-2.0, MIT, or BSD licensed equivalent.

## 5. Regulatory Alignment
* **RBI Master Direction Chapter IV & VII:** Third-party software supply chain risk management.
* **PCI-DSS v4.0 Requirement 6.3:** Identification and mitigation of vulnerabilities in third-party software components.

---

## 6. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Technical stage specification modeling, failure mode trees, and regulatory mapping.
* **Engineering Review & Verification:** All thresholds, configurations, tooling parameters, and remediation procedures were reviewed and verified by the candidate (Love Kumar).
