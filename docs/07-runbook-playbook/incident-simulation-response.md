# Incident Simulation Response: The Friday 5:07 PM Disaster

## 1. Incident Scenario Briefing
* **Incident Date & Time:** Friday, 16-OCT-2026, 17:07:00 IST (Peak Friday Evening UPI Traffic Window).
* **Context:** A developer on the payment core team pushed an emergency "critical hotfix" aimed at patching a UPI rounding bug, using an expedited pipeline path that bypassed the pre-production staging environment.
* **Canary Runtime:** The canary deployment (Green, 10% traffic) had been operating for 8 minutes when three critical alerts fired simultaneously across Prometheus Alertmanager.

> **Simulation Methodology Note:** This document records a tabletop operational simulation drill based on the scenario briefing in Part B. All timestamps, recovery metrics, and rollback timings represent modeled architectural calculations and simulated playbook execution, not physical production measurements.
>
> **Derivation of the 45-Second Rollback Window:**
> - *T+0 to T+20s:* Prometheus evaluates the error rate every 5 seconds; sustained breach of > 5.0% for 20 seconds trips `NovaPayHighHTTP5xxRate`.
> - *T+20s to T+25s:* Alertmanager dispatches the automated Category A rollback webhook.
> - *T+25s to T+45s:* Automated rollback script applies declarative VirtualService patch (`blue: 100, green: 0`); Envoy sidecars acknowledge and shift L7 ingress traffic within 20 seconds.

---

## 2. Simultaneous Alert Ingestion (T+0: 17:07:00 IST)

```
[ ALERT 1: CRITICAL ] HTTP 500 Error Rate at 12.4% (Threshold: 5.0%)
[ ALERT 2: HIGH     ] PostgreSQL Connection Pool Exhaustion on Primary (> 92% active)
[ ALERT 3: CRITICAL ] Downstream Payment Gateway Timeout Rate at 35.2% (Threshold: 10.0%)
```

---

## 3. Minute-by-Minute Decision Timeline

```
17:07:00 [T+0]    ──> Three simultaneous critical alerts fire across Alertmanager
17:07:15 [T+15s]  ──> Prometheus groups alerts; identifies canary green fleet as origin
17:07:25 [T+25s]  ──> Automated Category A Rollback Engine triggers (Error > 5%, Timeout > 10%)
17:07:45 [T+45s]  ──> Istio VirtualService weights set: Blue=100%, Green=0%
17:08:15 [T+1m15] ──> Traffic fully restored to Blue baseline; HTTP 500 error drops to 0.01%
17:09:00 [T+2m]   ──> Automated SEV-1 Slack notification & PagerDuty page to CTO and CISO
17:12:00 [T+5m]   ──> PostgreSQL connections unblock as failed canary pods are quarantined
17:17:00 [T+10m]  ──> SRE Lead confirms p99 latency < 42ms; Status Page updated
17:22:00 [T+15m]  ──> Automated financial transaction reconciliation confirms 0 double debits
17:45:00 [T+38m]  ──> Formal RBI incident notification report generated
```

### Detailed Timestamped Response Log

#### 17:07:00 IST (T+0): Alert Ingestion & Correlation
* Prometheus detects HTTP 500 error rate jumping from 0.02% to 12.4% on `/api/v1/payments`.
* Alertmanager groups `NovaPayHighHTTP5xxRate`, `NovaPayDBConnectionPoolExhaustion`, and `NovaPayPaymentGatewayTimeoutRate` into a single incident cluster: `Cluster-Canary-Failure-Green`.

#### 17:07:25 IST (T+25s): Automated Rollback Activation (Category A)
* Because the HTTP 500 error rate breached the **5.0% threshold for > 20s**, the automated pipeline rollback hook trips without waiting for human intervention.
* The script [`pipeline/scripts/verify-rollback.sh`](../../pipeline/scripts/verify-rollback.sh) executes against the cluster:
  * Istio VirtualService weight for `green` is forced to **0%**.
  * Istio VirtualService weight for `blue` is restored to **100%**.

#### 17:07:45 IST (T+45s): Traffic Cutback & Ingress Re-Routing
* Envoy proxies acknowledge weight reconfiguration. 100% of incoming UPI, IMPS, and card requests are immediately routed to the proven stable `blue` baseline pods.
* In-flight requests on `green` are cleanly rejected or rerouted.

#### 17:08:15 IST (T+1m 15s): Metric Normalization
* HTTP 500 error rate on production endpoints plummets to **0.01%**.
* p99 payment latency returns to **38ms** (well within the 300ms SLA).

#### 17:09:00 IST (T+2m): War Room & Stakeholder Escalation
* PagerDuty wakes on-call SRE Lead and pages VP Engineering (Arjun Singh) and CISO (Kavitha Rao).
* Automated Slack channel `#incident-20261016-sev1` is provisioned with live Grafana dashboard embeds.

#### 17:12:00 IST (T+5m): Database Connection Recovery
* The failed green pods are quarantined with `kubectl cordon` and scaled to 0.
* HikariCP connection pool on the primary Aurora PostgreSQL instance drops from 92% to 22% active connections.

#### 17:22:00 IST (T+15m): Financial Audit & Reconciliation
* Automated reconciliation job inspects all transactions processed between 16:59 and 17:08 IST.
* Out of 14,200 requests during the 8-minute canary window, exactly **342 transactions** failed with gateway timeouts.
* Because NovaPay's service enforces database idempotency keys, zero customer accounts experienced duplicate debits. All 342 failed transactions were safely credited back to customers.

---

## 4. Root Cause Analysis (5 Whys Framework)

1. **Why did the production canary fail?**
   The hotfix introduced a blocking database query inside the payment loop that held open a database connection while waiting for a synchronous external gateway response.
2. **Why did this cause connection pool exhaustion?**
   When the external payment gateway experienced a minor latency surge, all available HikariCP database connections were held waiting for HTTP timeouts, starving other queries.
3. **Why wasn't this caught in load testing?**
   The developer used an emergency hotfix branch that skipped the Pre-Production load test gate.
4. **Why was the hotfix branch allowed to skip Pre-Production?**
   The legacy CI/CD workflow configuration permitted a `--bypass-staging` flag for PRs tagged `hotfix/*`.
5. **Why did the policy permit this flag?**
   Historical change control relied on human honor system during emergencies rather than un-bypassable Policy-as-Code admission rules.

---

## 5. Formal Post-Mortem Report

| Section | Incident Post-Mortem Record |
| :--- | :--- |
| **Incident Title** | Canary Connection Pool Exhaustion on Hotfix Release v1.1.2 |
| **Severity** | **SEV-1** (Critical Financial Core Engine Degradation) |
| **Duration** | 45 Seconds of degraded canary traffic; 0 seconds of total outage |
| **Customer Impact** | 342 failed payment attempts (safely reconciled; 0 duplicate debits) |
| **Root Cause** | Connection leak inside un-canaried hotfix code combined with gateway timeout |
| **Lead Responders** | Love Kumar (DevOps Lead), Arjun Singh (VP Eng), Kavitha Rao (CISO) |

### Corrective Action Items (Remediation Plan)

| Action Item | Owner | Target Date | Status |
| :--- | :--- | :--- | :--- |
| **ACT-01:** Remove `--bypass-staging` flag from CI; enforce that hotfixes MUST pass ephemeral load tests. | DevOps Lead | Immediate | **COMPLETED** |
| **ACT-02:** Codify OPA policy enforcing that connection pool allocations cannot be held open across external HTTP calls. | SecOps Lead | Day + 3 | In Progress |
| **ACT-03:** Configure Resilience4j Circuit Breaker with strict 2-second timeout on all partner gateway clients. | Dev Lead | Day + 2 | In Progress |
| **ACT-04:** Submit formal statutory incident disclosure report to RBI Department of Supervision. | Compliance Lead | Day + 1 | Drafted |

---

## 6. Synthesis: Did the Pipeline Architecture Work?
**YES.** Despite an improper hotfix bypassing pre-production, the **Automated Rollback Engine succeeded completely**:
* Detection and automated rollback executed in **< 45 seconds**.
* NovaPay's Blue-Green baseline absorbed 100% of traffic immediately.
* Mean Time to Recovery (MTTR) was **under 2 minutes** (crushing the previous 4.5-hour legacy benchmark).
* Zero customer funds were compromised.

---

## 7. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Constructing Friday 5:07 PM disaster simulation narrative, minute-by-minute decision log, and 5 Whys root cause analysis table.
* **Engineering Review & Verification:** Incident chronology, rollback sequence, and statutory RBI reporting disclosures were reviewed and verified by candidate Love Kumar. All timestamps and metrics represent a simulated tabletop drill.
