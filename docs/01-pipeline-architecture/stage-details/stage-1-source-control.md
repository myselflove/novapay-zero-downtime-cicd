# Stage 1: Source Control & Trigger Integrity Specification

## 1. Stage Overview
* **Stage ID:** `STAGE-01-SOURCE-CONTROL`
* **Canonical Role:** Source code authentication, change tracking, and pull request integrity.
* **Tooling:** GitHub Enterprise, Git 2.40+, OpenSSH / GnuPG.
* **SLA Target:** < 1 minute.

## 2. Configuration Parameters
* **Branching Model:** Trunk-Based Development. Feature branches live < 24 hours.
* **Branch Protection Rules:**
  * Mandatory status checks to pass before merging (`build`, `sast`, `container-scan`).
  * Minimum 2 senior code review approvals required.
  * Dismiss stale pull request approvals when new commits are pushed.
  * Direct push to `main` and `release/*` branches is strictly disabled (enforced by GitHub RBAC).
* **Cryptographic Verification:**
  * GPG / SSH commit signing mandatory for all commit authors.
  * Unsigned commits or invalid signatures immediately reject pull request workflows.

## 3. Thresholds & Pass/Fail Criteria
* **Signed Commits:** 100% of commits in pull request must be cryptographically signed.
* **Branch Status:** Branch must be up-to-date with `main` prior to merge.
* **File Size Limit:** No binary files or files > 10MB permitted in git history (preventing secret leakages).

## 4. Failure Modes & Remediation
* **Failure: Unsigned Commit Detected**
  * *Root Cause:* Developer committed using unconfigured git client.
  * *Remediation:* Developer runs `git commit --amend -S` with valid GPG key and force-pushes feature branch.
* **Failure: Direct Push Attempted**
  * *Root Cause:* Attempted bypass of PR review process.
  * *Remediation:* Push rejected by server hook; engineer must create a standard feature branch and PR.

## 5. Regulatory Alignment
* **RBI Master Direction Chapter III:** Mandates documented, authorized change tracking for all system modifications.
* **PCI-DSS v4.0 Requirement 6.5:** Requires authorized change controls and prevention of unauthorized production modifications.

---

## 6. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Technical stage specification modeling, failure mode trees, and regulatory mapping.
* **Engineering Review & Verification:** All thresholds, configurations, tooling parameters, and remediation procedures were reviewed and verified by the candidate (Love Kumar).
