# NovaPay Incident Response Playbook

## Document Metadata
* **Classification:** Strictly Confidential - Banking Security & Operations
* **Governance Authority:** Technology Risk Committee (TRC)
* **Regulatory Compliance:** RBI Master Direction on IT Risk (Chapter VI), CERT-In Cyber Incident Reporting Guidelines

---

## 1. Incident Severity Classification & Response SLAs

| Severity Level | Definition & Financial Impact | Response SLA | Resolution Target | Escalation Contacts |
| :--- | :--- | :--- | :--- | :--- |
| **SEV-1** | **Critical Payment Outage**<br>Core payment rail down; data corruption risk; customer transaction failure rate > 5% | **< 5 min** | **< 15 min** | CTO (Priya Mehta)<br>CISO (Kavitha Rao)<br>VP Eng (Arjun Singh)<br>SRE Lead |
| **SEV-2** | **Major Service Degradation**<br>Single payment rail down (e.g. IMPS down while UPI operates); failure rate > 10% | **< 15 min** | **< 1 hour** | VP Engineering<br>SRE Lead<br>Lead DBA |
| **SEV-3** | **Minor Operational Degradation**<br>Admin dashboard latency, non-critical report delay; workaround available | **< 1 hour** | **< 4 hours** | On-Call SRE<br>Engineering Tech Lead |
| **SEV-4** | **Cosmetic / Minor Bug**<br>Zero customer transaction or security impact | **Next Business Day** | **Next Sprint** | Assigned Service Team |

---

## 2. Seven-Step Incident Response Workflow

```
[ 1. DETECT ] ──> [ 2. TRIAGE ] ──> [ 3. WAR ROOM ] ──> [ 4. CONTAIN ]
                                                              │
┌─────────────────────────────────────────────────────────────┘
▼
[ 5. COMMUNICATE ] ──> [ 6. RESOLVE ] ──> [ 7. POST-MORTEM ]
```

### Detailed Procedures
1. **Step 1: Automated Detection:**
   Prometheus alerts dispatch pages via PagerDuty. Primary on-call acknowledges page within 5 minutes.
2. **Step 2: Rapid Triage:**
   Validate severity level against the classification matrix. If payment error rate > 5%, immediately classify as **SEV-1**.
3. **Step 3: War Room Provisioning:**
   * Provision dedicated incident Slack channel: `#incident-YYYYMMDD-sevX`.
   * Open dedicated video bridge for responders.
   * Designate Incident Commander (IC), Technical Lead (TL), and Scribe.
4. **Step 4: Immediate Containment (Stop the Bleeding):**
   * If incident was preceded by a release within the last 2 hours: **EXECUTE IMMEDIATE ROLLBACK**.
   * Run: `./pipeline/scripts/verify-rollback.sh novapay-backend blue`.
   * Reset Istio VirtualService weights to 100% stable baseline.
5. **Step 5: Communication Protocol:**
   * Publish internal stakeholder status update every **15 minutes** for SEV-1.
   * Update external public status page (`status.novapay.bank`).
   * If incident exceeds 30 minutes, prepare preliminary statutory report for the RBI.
6. **Step 6: Resolution Verification:**
   * Confirm error rate drops below 0.10% and p99 latency < 300ms across all availability zones.
   * Reconcile any in-flight transactions; ensure 0 duplicate debits.
7. **Step 7: Blameless Post-Mortem:**
   * Schedule retrospective within 24 hours.
   * Document timeline, 5 Whys, and corrective action items.

---

## 3. Communication Templates & Notification Scripts

### A. Internal War Room Broadcast (Slack / Teams)
```markdown
🚨 **SEV-1 INCIDENT DECLARED: UPI Payment Processing Degradation**
* **Incident Commander:** [Name]
* **Impact:** Ingress 5xx error rate at 12%; Canary version undergoing automated rollback.
* **Current Action:** Traffic redirected 100% to Blue baseline; verifying pod health.
* **Bridge:** https://zoom.us/j/novapay-warroom
* **Status Channel:** #incident-20261016-sev1
* **Next Update:** 17:22 IST (in 15 minutes)
```

### B. Public Customer Status Page
```markdown
**Investigating: Core UPI Payment Processing Disruption**
We are currently addressing an intermittent disruption affecting UPI payment processing.
Our automated traffic safety systems have engaged, and payment routing is normalizing.
Customer account balances are fully secure.
Next update will be published within 15 minutes.
```

### C. Statutory RBI Incident Disclosure (Within 2 Hours)
```markdown
**FORM FOR REPORTING TECHNOLOGY / CYBER INCIDENTS TO RBI**
(Under RBI Master Direction on IT Governance, Risk and Controls, 2023)

1. Name of the Regulated Entity: NovaPay Digital Bank
2. Date and Time of Occurrence: 16-OCT-2026 17:07 IST
3. Systems Impacted: NovaPay Core Transaction Switch (UPI & IMPS)
4. Nature of Incident: High error rate surge following canary deployment
5. Root Cause: Hotfix branch bypassed pre-production load test gate; connection pool exhaustion.
6. Mitigation Executed: Automated Category A rollback restored stable baseline within 45 seconds.
7. Total Impact Duration: 45 seconds. Total affected transactions: 342.
8. Customer Financial Loss: Rs. 0.00 (All transactions safely reconciled).
9. Preventative Control Implemented: Pipeline policy-as-code gate enforcing un-bypassable staging sign-off.
```

---

## 4. Post-Mortem Standard & Action Item Tracking
Every incident review must produce actionable Jira tickets with clear owners and non-negotiable completion dates. The post-mortem document must be signed off by both the **VP of Engineering** and **CISO**.

### Friday 5:07 PM IST Post-Mortem Remediation Action Items
| Action Item ID | Preventative Engineering Control | Target Deliverable | Responsible Lead | Target Completion | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **ACT-2026-01** | Enforce OPA Rego gate blocking deployments during scheduled banking blackout windows. | [`pipeline/scripts/check-blackout-window.sh`](../pipeline/scripts/check-blackout-window.sh) | SRE Platform Lead (Arjun Singh) | Immediate | **DONE** |
| **ACT-2026-02** | Configure HikariCP connection pool circuit breaker & read-replica query routing. | [`app/novapay-backend/src/main/resources/`](../app/novapay-backend/src/main/resources/) | Core Backend Lead (Vikram Das) | 24 Hours | **DONE** |
| **ACT-2026-03** | Codify pre-activation Knight Capital replica parity check before traffic promotion. | [`pipeline/scripts/verify-deployment.sh`](../pipeline/scripts/verify-deployment.sh) | DevOps Architect (Love Kumar) | Immediate | **DONE** |
| **ACT-2026-04** | Formalize automated Welch's t-test statistical abort within 1-2% canary phase. | [`pipeline/scripts/synthetic-canary-test.py`](../pipeline/scripts/synthetic-canary-test.py) | Data Platform Lead (Priya Nair) | Immediate | **DONE** |
| **ACT-2026-05** | Submit formal statutory incident disclosure form to Reserve Bank of India. | [`runbooks/incident-playbook.md`](incident-playbook.md) | Chief Compliance Officer (Deepak Nair) | 2 Hours | **SUBMITTED** |

---

## 5. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Incident communication templates, RBI regulatory reporting formats, and post-mortem tracking standard.
* **Engineering Review & Verification:** All escalation procedures, incident timelines, communication templates, and regulatory disclosure formats were reviewed and verified by the candidate (Love Kumar).
