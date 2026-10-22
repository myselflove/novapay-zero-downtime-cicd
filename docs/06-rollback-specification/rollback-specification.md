# Deliverable 6: Automated Rollback Trigger Specification & Incident Recovery

## 1. Executive Summary & Rollback Philosophy
In digital banking, deployment failure is an inevitable operational reality. What separates fragile architectures from five-nines financial infrastructure is **Mean Time to Recovery (MTTR)**. NovaPay previously suffered from a **4.5-hour MTTR** because rollback required manual triage, human decision delays, and unscripted server rollbacks.

NovaPay replaces manual reaction with an **Automated Rollback Engine** integrated into Prometheus, Alertmanager, and Istio Service Mesh. Rollbacks are codified into three explicit categories with automated execution targets as fast as **< 45 seconds**.

---

## 2. Three-Tiered Rollback Category Taxonomy

```
[ Category A: Immediate (< 60s) ] ──> Fully Automated Machine Execution (No Human Intervention)
[ Category B: Escalated (< 15m)  ] ──> Semi-Automated with SRE One-Click Confirmation
[ Category C: Manual Governance  ] ──> Change Advisory Board (CAB) & Executive Decisional Flow
```

### Category A: Immediate Automated Rollback (< 60 Seconds Target)
Executed automatically by the pipeline engine without requiring human approval. Triggered when immediate, unambiguous system degradation threatens customer funds or transaction integrity.

| Trigger ID | Detection Metric & Source | Detection Threshold | Window | Automated Action Executed |
| :--- | :--- | :--- | :--- | :--- |
| **TRG-A1** | HTTP 5xx Error Spike (Envoy) | `rate(http_requests_total{status=~"5.."}[1m]) > 5.0%` | 30s | Istio VirtualService sets Canary=0%, Blue=100% |
| **TRG-A2** | Latency Regression (Prometheus) | `p99 latency > 300ms` on payment endpoints | 60s | Istio resets traffic to stable baseline |
| **TRG-A3** | Kubernetes CrashLoopBackOff | Pod restart count > 2 across canary replica set | Immediate | Deployment halted; canary pods isolated |
| **TRG-A4** | Gateway Timeout Surge | Downstream payment gateway timeout rate > 10% | 45s | Resilience4j circuit breaker trips + rollback |
| **TRG-A5** | Critical Health Probe Failure | Spring Boot `/actuator/health/readiness` DOWN | 2 probes (10s) | K8s endpoint controller strips pod from mesh |

### Category B: Escalated Fast Rollback (< 15 Minutes Target)
Triggered by complex systemic degradation that requires automated alert correlation and swift SRE Lead validation.

| Trigger ID | Detection Metric & Source | Detection Threshold | Escalation Path | Execution Mechanism |
| :--- | :--- | :--- | :--- | :--- |
| **TRG-B1** | Error Budget Burn Rate | 1-hour error budget burn rate > 14.4x (SRE standard) | PagerDuty to SRE Lead + Slack | One-click GitHub Actions rollback workflow |
| **TRG-B2** | Connection Pool Saturation | HikariCP active connection pool > 85% capacity | Alertmanager to Lead DBA | Automated connection drain + traffic shift |
| **TRG-B3** | JVM Memory Leak / OOM Risk | JVM Old Gen memory utilization > 90% post-GC | SRE On-Call Engineer | Memory heap dump captured + rollback |
| **TRG-B4** | Synthetic Transaction Failure | Synthetic transaction robot fails 3 consecutive checks | QA Automation Lead | Automated traffic reduction to 0% |

### Category C: Manual Business & Regulatory Rollback
Triggered by non-technical anomalies, business logic discrepancies, or external regulatory directives:
* **Business Logic Error:** Payments debiting incorrectly or improper interest calculation discovered during post-release audit.
* **Regulatory Order:** Immediate directive from RBI or NPCI requiring suspension of a specific payment feature.
* **Approval Authority:** Requires dual sign-off from **Head of Compliance (Deepak Nair)** and **VP Engineering (Arjun Singh)**.

---

## 3. The 8-Step Rollback Execution Workflow

When a rollback condition fires, the operational engine executes the canonical **8-Step Rollback Sequence**:

```
[ 1. DETECT ] ──> [ 2. CORRELATE ] ──> [ 3. FREEZE ] ──> [ 4. ROLLBACK ]
                                                                │
┌───────────────────────────────────────────────────────────────┘
▼
[ 5. VERIFY ] ──> [ 6. NOTIFY ] ──> [ 7. INCIDENT ] ──> [ 8. POST-MORTEM ]
```

1. **Step 1: DETECT**
   Prometheus alert fires within 30 seconds of threshold breach (e.g. HTTP 500 error rate reaches 12%).
2. **Step 2: CORRELATE**
   Alertmanager groups related alerts across ingress, pods, and database layers to identify the root component and prevent alert fatigue.
3. **Step 3: FREEZE**
   Automated webhook signals the CI/CD pipeline and ArgoCD to freeze all in-flight deployments and block subsequent promotions.
4. **Step 4: ROLLBACK**
   * Category A: The automated rollback script [`pipeline/scripts/verify-rollback.sh`](../../pipeline/scripts/verify-rollback.sh) resets the Istio VirtualService weights atomically to `blue: 100, green: 0`.
   * Execution time: **< 45 seconds**.
5. **Step 5: VERIFY**
   Automated verification script checks:
   * Istio VirtualService weight confirmation.
   * HTTP 500 error rate drops below 0.10%.
   * p99 latency returns < 300ms.
   * Database connection pool returns to normal baseline (< 30%).
6. **Step 6: NOTIFY**
   Automated notification dispatched via Slack `#incident-war-room`, Microsoft Teams, and internal status page.
7. **Step 7: INCIDENT REGISTRATION**
   Automated Jira SEV-1 ticket created with attached Prometheus metric graphs and timestamped logs.
8. **Step 8: POST-MORTEM**
   Blameless post-mortem scheduled within 24 hours to analyze root cause and codify new automated gates.

---

## 4. Post-Rollback Verification & Customer Impact Assessment
Immediately following traffic restoration, the SRE team executes the automated verification suite:
* **Customer Transaction Audit:** Query `payment_transactions` to identify any in-flight transactions left in `INITIATED` state during the cutback.
* **Idempotent Reconciliation:** Automated reconciliation job re-queries upstream NPCI / partner gateways to resolve unconfirmed payments without double debiting.
* **Data Integrity Check:** Verify zero orphan records or uncommitted database transactions.

---

## 5. Cross-Reference & Deliverable Alignment
* Alerting Rules Definition: See [`pipeline/policies/alerting-rules.yaml`](../../pipeline/policies/alerting-rules.yaml)
* Rollback Script: See [`pipeline/scripts/verify-rollback.sh`](../../pipeline/scripts/verify-rollback.sh)
* Incident Playbook: See [Deliverable 7: Runbook & Incident Playbook](../07-runbook-playbook/runbook-playbook.md)
* Real-Time Dashboards: See [Deliverable 8: Observability](../08-observability/observability.md)

---

## 6. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Establishing 3-tier rollback taxonomy (Category A, B, C), Prometheus alerting rule expressions, and post-rollback idempotent reconciliation workflows.
* **Engineering Review & Verification:** Alerting thresholds and recovery logic were reviewed by candidate Love Kumar. 45-second recovery window represents a modeled calculation and simulation drill.
