# Stage 2: Build, Compilation & Unit Test Specification

## 1. Stage Overview
* **Stage ID:** `STAGE-02-BUILD-COMPILATION`
* **Canonical Role:** Source compilation, bytecode generation, isolated unit test execution, and code coverage measurement.
* **Tooling:** Apache Maven 3.9+, Eclipse Temurin OpenJDK 21 (LTS), Jacoco 0.8.12, JUnit 5.
* **SLA Target:** < 4 minutes.

## 2. Configuration Parameters
* **Compiler Flags:** `-Xlint:all -Werror -parameters` (Zero compiler warnings tolerated).
* **JVM Performance:** `-XX:+UseG1GC -XX:MaxRAMPercentage=75.0`.
* **Reproducible Builds:** Enforce dependency checksums via `pom.xml` dependency management.
* **Jacoco Configuration:** Coverage verified at bundle level during `mvn test`.

## 3. Thresholds & Pass/Fail Criteria
* **Line Coverage:** Minimum **80.0%** across all business service and controller classes.
* **Branch Coverage:** Minimum **70.0%** across all conditional execution paths.
* **Unit Test Pass Rate:** Strictly **100%** (Zero test failures or errors tolerated).
* **Flaky Tests:** Any test failing intermittently is quarantined; build is rejected.

## 4. Failure Modes & Remediation
* **Failure: Coverage Check Below 80%**
  * *Root Cause:* New business logic introduced without corresponding unit tests.
  * *Remediation:* Developer inspects `target/site/jacoco/index.html`, identifies red uncovered execution blocks, adds JUnit 5 parameterized tests, and pushes update.
* **Failure: Compilation Error or Warning**
  * *Root Cause:* Incompatible Java 21 syntax or deprecated API usage.
  * *Remediation:* Fix code against standard Java 21 LTS specifications.

## 5. Regulatory Alignment
* **RBI Master Direction Chapter V:** Automated verification of code correctness before entering staging environments.
* **PCI-DSS v4.0 Requirement 6.2:** Custom code must be reviewed and tested for functional accuracy.

---

## 6. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Technical stage specification modeling, failure mode trees, and regulatory mapping.
* **Engineering Review & Verification:** All thresholds, configurations, tooling parameters, and remediation procedures were reviewed and verified by the candidate (Love Kumar).
