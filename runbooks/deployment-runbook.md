# NovaPay Production Deployment Runbook

## Document Metadata
* **Classification:** Strictly Confidential - Banking Infrastructure
* **Owner:** SRE Platform Team & Release Management
* **Target Audience:** On-Call SRE Engineers (The 3 AM Standard)
* **Scope:** All core payment processing deployments for NovaPay Digital Bank

---

## 1. Quick Emergency Reference (Out-of-Band Kill-Switch)
If an active deployment degrades production and the CI/CD pipeline / GitHub Actions is unreachable, execute the out-of-band kill-switch via the secure bastion terminal:

```bash
# 1. Force Istio VirtualService traffic 100% back to Blue stable baseline
kubectl patch virtualservice novapay-backend-virtualservice -n novapay-prod --type merge -p '
{
  "spec": {
    "http": [
      {
        "route": [
          {"destination": {"host": "novapay-backend", "subset": "blue"}, "weight": 100},
          {"destination": {"host": "novapay-backend", "subset": "green"}, "weight": 0}
        ]
      }
    ]
  }
}'

# 2. Verify traffic cutover
kubectl get virtualservice novapay-backend-virtualservice -n novapay-prod -o yaml

# 3. Quarantining failing canary pods
kubectl scale deployment novapay-backend-green -n novapay-prod --replicas=0
```

---

## 2. Pre-Deployment Execution Checklist

Before initiating any deployment workflow, verify every prerequisite:

- [ ] **1. Blackout Calendar Check:** Verify current timestamp is NOT within a scheduled blackout period:
  * Salary Days: 1st, 7th, 15th of the month.
  * Month-End Close: 28th to 31st of the month.
  * Major Festivals: Diwali, Eid, Holi, Christmas.
  * RBI Settlement Window: 16:30 to 17:30 IST daily.
- [ ] **2. Code Review & Cryptographic Signatures:** Verify pull request has 2 senior approvals and 100% GPG signed commits.
- [ ] **3. Automated Compliance Gates:** Verify in GitHub Actions that SAST (0 Critical), Trivy (0 Critical CVE), DAST, and OPA passed.
- [ ] **4. Database Migration Status:** If release contains database migration, confirm Expand-Contract script was certified by Lead DBA.
- [ ] **5. UAT & Compliance Sign-Off:** Written confirmation from Product Owner and Compliance Officer attached to Jira release ticket.
- [ ] **6. Infrastructure Health:** Confirm PostgreSQL connection pool usage is < 40% and Redis cluster status is GREEN.
- [ ] **7. On-Call Coverage:** Primary SRE on-call engineer confirmed active on PagerDuty.
- [ ] **8. Rollback Target Verified:** Target stable baseline SHA identified in deployment parameters.

---

## 3. Standard Deployment Execution Sequence

### Phase 1: Triggering the Release
1. Navigate to GitHub Actions: `NovaPay Production Continuous Delivery - Zero-Downtime Canary`.
2. Click **Run workflow**.
3. Input parameters:
   * `target_version`: e.g. `v1.2.0`
   * `rollback_baseline_sha`: e.g. `HEAD~1`
4. Release Manager and SRE Lead review and approve the **Dual Approval Gate**.

### Phase 2: Canary Progression Monitoring
The automated pipeline manages traffic progression in 4 phases:
* **Canary Phase 1 (10% Traffic, 5m):** Monitor Grafana Engineering Dashboard (`novapay-eng-ops`). If HTTP 500 > 1.0% or p99 > 300ms, abort immediately.
* **Canary Phase 2 (25% Traffic, 5m):** Statistical validation via Welch's t-test.
* **Canary Phase 3 (50% Traffic, 5m):** Validate database connection pooling and CPU saturation.
* **Canary Phase 4 (100% Cutover):** Istio VirtualService routes 100% of traffic to Green. Blue environment enters graceful 60-second drain window.

### Phase 3: Post-Deployment Smoke Verification
Execute the automated post-deployment smoke verification command:

```bash
# Run automated verification suite against production ingress
./pipeline/scripts/verify-rollback.sh novapay-backend green
```

Expected Output:
* Ingress HTTP status: `200 OK`
* Canary version check: `/api/v1/canary/version` reports `zeroDowntimeVerified: true`
* p99 payment latency: `< 45ms`
* Dropped transactions: `0`

---

## 4. Troubleshooting Decision Flowcharts

### Issue A: High Error Rate in Canary Phase
* **Symptom:** HTTP 500 error rate jumps to > 2.0% during Canary Phase 1 or 2.
* **Decision:**
  * Automated rollback should fire within 45s.
  * If automated hook does not fire within 60s, **trigger Out-of-Band Kill-Switch manually**.
  * File SEV-1 incident ticket and page SRE Lead.

### Issue B: Database Migration Lock Contention
* **Symptom:** Query latency increases by > 15% during Expand or Migrate phase.
* **Decision:**
  * Cancel active migration backend in PostgreSQL: `SELECT pg_cancel_backend(pid) FROM pg_stat_activity WHERE query ILIKE '%backfill%';`
  * Increase throttling sleep window from `0.1s` to `0.5s` and reduce batch size from `1000` to `250`.

---

## 5. Automated Operational Scripts & Verification Commands

On-call engineers can run the following automated operational scripts directly from the secure bastion:

```bash
# 1. Enforce banking blackout calendar (mitigates SBI YONO cascading bottlenecks)
./pipeline/scripts/check-blackout-window.sh

# 2. Verify 100% pod image hash and ConfigMap parity (mitigates Knight Capital drift)
./pipeline/scripts/verify-deployment.sh novapay-prod app=novapay

# 3. Trigger immediate automated emergency rollback (< 60s SLA)
./pipeline/scripts/trigger-rollback.sh novapay-prod "OPERATOR_MANUAL_TRIGGER" blue
```

### Automated Slack & PagerDuty Alert Payload Schema
All automated rollback and SEV-1 alert hooks emit standard JSON payloads to `#novapay-alerts`:

```json
{
  "channel": "#novapay-incidents",
  "username": "NovaPay-Release-Guardian",
  "text": "CRITICAL: Automated Rollback Triggered for novapay-prod",
  "attachments": [
    {
      "color": "danger",
      "title": "SEV-1 Rollback Event",
      "fields": [
        { "title": "Environment", "value": "Production", "short": true },
        { "title": "Trigger Reason", "value": "HTTP 5xx > 5.0% for 60s", "short": true },
        { "title": "Target State", "value": "100% Blue Baseline Restored", "short": true },
        { "title": "Execution Duration", "value": "18 seconds", "short": true }
      ]
    }
  ]
}
```

---

## 6. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Operational runbook structuring, incident step sequencing, and emergency rollback kill-switch command syntax.
* **Engineering Review & Verification:** All operational runbook steps, command syntaxes, rollback procedures, and troubleshooting trees were reviewed and verified by the candidate (Love Kumar).
