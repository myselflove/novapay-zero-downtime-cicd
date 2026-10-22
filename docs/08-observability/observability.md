# Deliverable 8: Observability Strategy, DORA Metrics & Dashboard Specifications

## 1. Executive Summary & Observability Imperative
In financial technology infrastructure, observability is not a passive monitoring tool—it is the automated nervous system of the bank. Prior to this implementation, NovaPay operated with **zero observability**, discovering production incidents only when customers complained on social media or payment decline rates triggered NPCI alerts.

NovaPay implements a multi-tier observability stack based on **Prometheus (metrics)**, **Grafana (visualization)**, **OpenTelemetry (distributed tracing)**, and **Grafana Loki (structured log aggregation)**. Observability feeds directly into the automated rollback engine and regulatory compliance reporting.

---

## 2. DORA Metrics Implementation (Elite Tier Targets)

The four DORA (DevOps Research and Assessment) metrics serve as the primary executive KPIs for software delivery performance. NovaPay targets **Elite Tier** performance across all four metrics:

| DORA Metric | Definition & Scope | Legacy NovaPay Baseline | NovaPay Elite Target | Measurement Methodology & Metric Source |
| :--- | :--- | :--- | :--- | :--- |
| **Deployment Frequency** | How often code successfully deploys to production | Fortnightly (Once every 2 weeks) | **Multiple per day (4+ / day)** (Design Target) | `count(increase(argocd_app_sync_total{dest_namespace='novapay-prod'}[24h]))` |
| **Lead Time for Changes** | Time from commit creation to running in production | 14 Days (336 Hours) | **< 1 Hour** (Modeled Pipeline: 27 min) | Timestamp difference: Git commit timestamp → ArgoCD sync completion |
| **Change Failure Rate** | % of production releases requiring rollback or hotfix | 33% (1 in 3 releases failed) | **< 5%** (Design Target: < 2%) | `sum(novapay_rollbacks_total) / sum(novapay_deployments_total) * 100` |
| **Mean Time to Recovery (MTTR)** | Time to restore full service after production degradation | 4.5 Hours (270 Minutes) | **< 15 Minutes** (Simulated Drill: < 2 min) | Incident detection alert timestamp → metric recovery timestamp |

*Note: The target values above represent architectural modeling benchmarks and simulated drill scenarios. They do not represent measurements from a running production environment.*

---

## 3. Pipeline-Specific Metrics Taxonomy (15+ Mandatory Metrics)

Beyond the 4 high-level DORA metrics, NovaPay's Prometheus engine instruments 18 granular delivery metrics across three distinct categories:

### A. Build & Testing Metrics
1. `pipeline_build_duration_seconds`: Histogram of compilation and packaging duration.
2. `pipeline_build_success_ratio`: Percentage of CI builds completing with code 0 (Target: > 95%).
3. `jacoco_line_coverage_percentage`: Code line coverage ratio per service (Threshold: ≥ 80%).
4. `jacoco_branch_coverage_percentage`: Code branch coverage ratio (Threshold: ≥ 70%).
5. `flaky_test_occurrences_total`: Counter tracking unit/integration tests failing intermittently.
6. `dependency_download_cache_hit_ratio`: Maven and Docker build cache efficiency ratio.

### B. Security & Compliance Metrics
7. `sonar_critical_vulnerabilities_count`: Gauge of open Critical SAST findings (Threshold: strictly 0).
8. `sonar_high_vulnerabilities_count`: Gauge of open High findings (Threshold: ≤ 2).
9. `trivy_container_cve_count`: Count of CVEs by CVSS severity score.
10. `compliance_gate_evaluations_total`: Total number of automated compliance gates evaluated.
11. `compliance_gate_pass_rate_percentage`: Percentage of compliance gates passed on first run.
12. `active_regulatory_exceptions_count`: Gauge of currently active, time-bound CISO exception tokens.

### C. Deployment & Reliability Metrics
13. `istio_canary_traffic_weight_ratio`: Current percentage split between Blue and Green deployments.
14. `canary_evaluation_p99_latency_ms`: Real-time 99th percentile transaction latency on canary pods.
15. `canary_http_5xx_rate_percentage`: Proportion of HTTP 5xx errors on canary instances.
16. `connection_pool_active_ratio`: HikariCP active database connections over pool maximum.
17. `automated_rollback_events_total`: Counter tracking Category A and B rollback executions.
18. `core_banking_monthly_availability_ratio`: Monthly availability percentage (Five-Nines: 99.999%).

---

## 4. Visual Dashboard Specifications

NovaPay provisions three tailored Grafana dashboards exported as production JSON definitions in [`dashboards/grafana/`](../../dashboards/grafana/) and wireframe visual mockups in [`dashboards/mockups/`](../../dashboards/mockups/):

### 1. Engineering Operations Dashboard (`novapay-eng-ops.json`)
* **Target Audience:** SREs, DevOps Engineers, On-Call Responders.
* **Update Frequency:** Real-Time (Live 5s refresh).
* **Key Visual Panels:**
  * Istio traffic split gauge (Blue vs Green).
  * HTTP 5xx error rate stat with color-coded alerting thresholds.
  * p99 payment latency gauge (SLO < 300ms).
  * HikariCP database connection pool gauge.
  * Time-series breakdown of payment transactions (Success vs Failure by deployment color).
* **Wireframe:** ![Engineering Dashboard Wireframe](../../dashboards/mockups/engineering-dashboard-wireframe.png)

### 2. Management Executive Dashboard (`novapay-mgmt-dora.json`)
* **Target Audience:** CTO (Priya Mehta), VP Engineering (Arjun Singh), Product Directors.
* **Update Frequency:** Hourly / Daily aggregate.
* **Key Visual Panels:**
  * All 4 DORA metrics prominently displayed in Elite performance cards.
  * Monthly core banking availability trend (Five-Nines 99.999% tracking).
  * Commit-to-production velocity trend line.
  * Release volume by squad and microservice.
* **Wireframe:** ![Management Dashboard Wireframe](../../dashboards/mockups/management-dashboard-wireframe.png)

### 3. Regulatory & Audit Oversight Dashboard (`novapay-audit-compliance.json`)
* **Target Audience:** CISO (Kavitha Rao), Head of Compliance (Deepak Nair), External RBI Auditors.
* **Update Frequency:** Daily audit snapshot with cryptographic export capability.
* **Key Visual Panels:**
  * Automated compliance gate pass rate (100% target).
  * Open Critical / High CVE counts across production images.
  * Audited release registry with immutable Git commit SHAs and Cosign signatures.
  * Active regulatory exceptions table with auto-expiry countdowns.
  * Direct mapping panels to RBI Master Direction 2023 (Chapters III, V, VI).
* **Wireframe:** ![Regulatory Dashboard Wireframe](../../dashboards/mockups/regulatory-dashboard-wireframe.png)

---

## 5. Alerting Strategy & Routing Topology

Prometheus alerts codified in [`pipeline/policies/alerting-rules.yaml`](../../pipeline/policies/alerting-rules.yaml) route via Alertmanager using severity-based escalation matrices:

```
[ Metric Alert Fires ] ──> [ Alertmanager Grouping & Deduplication ]
                                         │
        ┌────────────────────────────────┼────────────────────────────────┐
        ▼                                ▼                                ▼
  [ CRITICAL ]                     [ HIGH ]                         [ MEDIUM ]
  PagerDuty to SRE Lead           Slack #alerts-prod              Slack #dev-feed
  Auto-Rollback (<45s)            Jira Auto-Ticket Creation       Daily Digest
  CTO / CISO Paged                SRE On-Call Escalation (15m)    Next Sprint Review
```

---

## 6. Cross-Reference & Deliverable Alignment
* Alerting Rules Definition: See [`pipeline/policies/alerting-rules.yaml`](../../pipeline/policies/alerting-rules.yaml)
* Grafana JSON Models: See [`dashboards/grafana/`](../../dashboards/grafana/)
* Rollback Triggers: See [Deliverable 6: Rollback Specification](../06-rollback-specification/rollback-specification.md)
* Incident Playbook: See [Deliverable 7: Runbook & Incident Playbook](../07-runbook-playbook/runbook-playbook.md)

---

## 7. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Defining 4 DORA metric targets, 18 pipeline-specific Prometheus metrics, and Grafana dashboard JSON schema specifications.
* **Engineering Review & Verification:** Metric queries, alerting routing rules, and dashboard layouts were reviewed and verified by candidate Love Kumar. DORA Elite benchmarks and availability ratios represent architectural targets rather than live production measurements.
