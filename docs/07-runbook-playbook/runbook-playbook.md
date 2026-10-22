# Deliverable 7: Production Deployment Runbook & Incident Response Playbook

## 1. Executive Summary & The "3 AM Standard"
Operational documentation in banking must withstand the **"3 AM Standard"**: *Can an on-call engineer with minimal context, awakened at 3:00 AM under extreme stress, execute this runbook and recover core systems without ambiguity or error?*

This deliverable provides:
1. **Production Deployment Runbook:** The codified step-by-step deployment procedure.
2. **Incident Response Playbook:** The severity-based triage, communication, and post-mortem protocol.

---

## 2. Pre-Deployment Checklist (8 Mandatory Items)

Before initiating any production change, the Release Manager and SRE Lead must verify and check off all eight items:

| # | Checklist Item | Mandatory Evidence Required | Verification Method |
| :--- | :--- | :--- | :--- |
| **1** | **Blackout Window Check** | Confirm date is NOT 1st, 7th, 15th, or 28th-31st of month | Automated CI Calendar Pre-Check |
| **2** | **Code Review & Signatures** | 2 Senior approvals; 100% GPG signed commits | GitHub PR Status Check |
| **3** | **Compliance Gates Passed** | 0 Critical SAST, 0 Critical CVEs, 0 DAST violations | Audit Record JSON in Security Lake |
| **4** | **DB Migration Certification** | Schema changes follow Expand-Contract; Lead DBA sign-off | Jira DB Migration Ticket |
| **5** | **Pre-Production UAT Sign-Off** | Formal written UAT approval from Product Owner | Signed Jira Release Ticket |
| **6** | **Database Backup Verification** | Aurora automated snapshot < 60 minutes old | AWS RDS API Snapshot Query |
| **7** | **On-Call Team Briefing** | Primary and Secondary SRE confirmed on PagerDuty schedule | PagerDuty On-Call Check |
| **8** | **Rollback Baseline Verified** | Previous stable container SHA identified and tested | VirtualService Rollback Config Ready |

---

## 3. Step-by-Step Production Execution Procedure

```
[ Step 1: Pre-Flight Verification ]
                │
                ▼
[ Step 2: Provision Green Pods via Helm ] ──( Health Failed )──> [ Abort: Pod Eviction ]
                │ (Healthy)
                ▼
[ Step 3: Canary Phase 1 (10% Traffic) ] ──( 5xx > 1% )────────> [ Category A Rollback ]
                │ (Metrics Normal 5m)
                ▼
[ Step 4: Canary Phase 2 (25% Traffic) ] ──( Latency > 300ms )──> [ Category B Rollback ]
                │ (Metrics Normal 5m)
                ▼
[ Step 5: Canary Phase 3 (50% Traffic) ] ──( DB Saturation )───> [ Pause & Investigate ]
                │ (Metrics Normal 5m)
                ▼
[ Step 6: Atomic 100% Cutover to Green ]
                │
                ▼
[ Step 7: Graceful 60s Blue Drain ]
                │
                ▼
[ Step 8: Post-Deployment Verification ]
```

### Detailed Execution Trees
* **IF Green pods fail startup probes:** Terminate rollout immediately; Blue continues handling 100% traffic. Zero customer impact.
* **IF HTTP 500 error rate exceeds 1.0% in Phase 1:** Pipeline trips Category A rollback. VirtualService reverts to `blue: 100, green: 0` in < 45 seconds.
* **IF p99 latency exceeds 300ms:** Welch's t-test statistical check rejects promotion. Traffic progression freezes.
* **IF all phases complete successfully:** Step 7 drains Blue connections over 60 seconds; Blue transitions to warm idle standby.

---

## 4. Incident Severity Classification Matrix

| Severity | Definition & Impact | Initial Response SLA | Escalation Path | Update Cadence |
| :--- | :--- | :--- | :--- | :--- |
| **SEV-1** | **Catastrophic Outage / Core Banking Down**<br>Total payment failure, data integrity risk, security breach | **< 5 Minutes** | CTO (Priya Mehta), CISO (Kavitha Rao), VP Eng, SRE Lead | Every 15 Minutes |
| **SEV-2** | **Major Feature Degradation**<br>> 10% of users affected, single payment rail degraded (e.g. IMPS down, UPI up) | **< 15 Minutes** | VP Engineering (Arjun Singh), SRE Lead, Lead DBA | Every 30 Minutes |
| **SEV-3** | **Minor Degradation / Workaround Exists**<br>< 5% of users affected, non-critical admin portal issue | **< 1 Hour** | SRE On-Call, Engineering Tech Lead | Hourly |
| **SEV-4** | **Cosmetic / Minor Operational Inconvenience**<br>Zero customer transaction impact | **Next Business Day** | Assigned Service Engineer | Daily |

---

## 5. Seven-Step Incident Response Workflow

1. **Detection & Alerting:** Automated Prometheus alert fires and pages on-call engineer via PagerDuty.
2. **Triage & Classification:** Engineer acknowledges alert within 5 minutes, validates metrics, and assigns SEV level.
3. **War Room Activation:** For SEV-1/SEV-2, automated Slack channel `#incident-YYYYMMDD-sevX` is provisioned. Zoom war room launched.
4. **Immediate Containment:** Execute predefined Category A or B rollback. Reset Istio weights to stable baseline.
5. **Stakeholder Communication:** Dispatch internal status updates and publish public status page alerts.
6. **Resolution & Restoration:** Confirm error rates drop below 0.10% and p99 latency < 300ms across all AZs.
7. **Post-Mortem & Remediation:** Conduct blameless retrospective within 24 hours; track remediation items in Jira.

---

## 6. Communication Templates

### Template 1: Initial Internal Slack Alert (SEV-1)
```
🚨 [INCIDENT ALERT - SEV-1] Core Payment Processing Degradation
- Incident Commander: [Name] | SRE Lead: [Name]
- Impact: Elevated HTTP 500 errors on UPI transaction endpoints (Current rate: ~12%)
- Immediate Action: Automated Category A rollback initiated via Istio mesh.
- Live War Room: #incident-20261016-sev1 / https://zoom.us/j/novapay-warroom
- Next Update: In 15 minutes.
```

### Template 2: External Customer Status Page Notification
```
Investigating - Core Payment Services Intermittent Degradation
We are currently investigating reports of intermittent transaction timeouts affecting UPI transfers.
Our automated traffic protection systems have isolated the affected components, and services are restoring.
Account balances and funds remain 100% secure. A further update will be posted within 15 minutes.
```

### Template 3: Statutory RBI Incident Report (Within 2 Hours)
```
FORM FOR REPORTING TECHNOLOGY INCIDENTS (RBI Master Direction Chapter VI)
To: Chief General Manager, Department of Supervision, Reserve Bank of India
Bank Name: NovaPay Digital Bank
Date and Time of Incident: 16-OCT-2026 17:07 IST
Incident Description: Surge in payment timeout errors following canary deployment.
Root Cause: Bypassed pre-production staging gate; downstream payment gateway timeout.
Customer Impact Duration: 4 minutes (17:07 to 17:11 IST). Total impacted transactions: 342.
Remediation Action Taken: Automated Category A rollback executed in 45 seconds. All in-flight payments reconciled. Zero customer financial loss.
Preventative Controls Implemented: Pipeline policy-as-code gate enforcing un-bypassable staging sign-off.
```

---

## 7. Blameless Post-Mortem Template

Every SEV-1 and SEV-2 incident requires a formal post-mortem:
* **Incident Summary:** Date, duration, impact, SEV level, lead responders.
* **Customer Impact:** Number of failed transactions, monetary value, duration of degradation.
* **Detailed Chronological Timeline:** Minute-by-minute decision log from T+0 to resolution.
* 5 Whys Root Cause Analysis: Systematic deep-dive into organizational and technical factors.
* What Went Well / What Went Poorly: Honest assessment of tooling, alerts, and communication.
* Action Items & Preventative Controls: Tracked Jira tasks with assigned owners and deadlines.

---

## 8. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Structuring production deployment checklists (3 AM standard), incident severity matrices (SEV-1 through SEV-4), communication templates, and blameless post-mortem framework.
* **Engineering Review & Verification:** Incident response procedures and statutory RBI reporting templates were reviewed and confirmed by candidate Love Kumar.
