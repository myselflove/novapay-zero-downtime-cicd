# Deliverable 2: NovaPay Zero-Downtime Deployment Strategies

## 1. Executive Overview
In high-volume banking systems such as NovaPay—processing real-time UPI, IMPS, and card payments—traditional maintenance windows are impossible. A 30-second service interruption during peak hours (10:00 AM–12:00 PM or 5:00 PM–8:00 PM IST) affects tens of thousands of transactions, creating regulatory non-conformances under NPCI Technical Decline Rate rules and violating RBI availability mandates.

NovaPay implements a dual deployment strategy:
1. **Blue-Green Deployments:** For major infrastructural upgrades, major framework version migrations, and database schema transitions requiring atomic fleet cutover.
2. **Progressive Canary Deployments:** For continuous microservice feature delivery, utilizing statistical analysis across a 4-phase progression envelope.

---

## 2. Deployment Topology Architecture
![NovaPay Deployment Topology](diagrams/deployment-topology.png)

*Source Draw.io XML definition available in [`diagrams/deployment-topology.drawio`](diagrams/deployment-topology.drawio).*

### Core Architectural Components
* **Istio Service Mesh Ingress Gateway:** Serves as the central L7 reverse proxy, terminating TLS 1.3 and enforcing mTLS across internal pod networks.
* **Istio VirtualService:** Programmatically splits traffic weights between `blue` and `green` subsets without DNS propagation delays.
* **Dual Deployment Namespaces:**
  * `novapay-prod-blue`: Baseline stable production environment (6 Pods minimum).
  * `novapay-prod-green`: Canary / Release candidate environment (6 Pods minimum).
* **Distributed Redis 7 Session Cluster:** 3-node multi-AZ ElastiCache Redis cluster decoupling user session state from pod instances.
* **Shared Persistence Layer:** Amazon Aurora PostgreSQL 16 (Multi-AZ) fronted by pgBouncer connection pooling.

---

## 3. Blue-Green Traffic Switching Protocol

The Blue-Green cutover follows a strictly ordered, 5-step transactional protocol:

```mermaid
sequenceDiagram
    autonumber
    actor CD as Argo CD (GitOps Engine)
    participant Green as novapay-prod-green (Candidate)
    participant VS as Istio VirtualService
    participant Blue as novapay-prod-blue (Stable)
    participant Client as UPI Client Gateway

    CD->>Green: 1. Deploy candidate image digest across 3 AZs
    Green-->>CD: Pods reach Ready state (Probes pass)
    CD->>Green: 2. Execute synthetic health checks (/api/v1/health/ping)
    CD->>VS: 3. Atomic VirtualService patch (blue: 0%, green: 100%)
    Client->>VS: Live payment requests instantly routed to Green
    VS->>Blue: 4. Graceful connection draining (60s HTTP / 300s settlement)
    CD->>Blue: 5. Transition Blue fleet to idle standby (ready for instant rollback)
```

### Detailed Sequence
1. **Step 1: Green Deployment Provisioning:**
   ArgoCD synchronizes the new image version to the idle environment (e.g. `green`). Pods are scheduled across 3 availability zones in Amazon EKS.
2. **Step 2: Automated Health Verification & Warm-Up:**
   * Kubernetes startup probes verify JVM initialization and class loading.
   * Synthetic health checks query `/actuator/health/readiness`.
   * Cache warm-up scripts pre-load high-frequency account routing caches from Redis.
3. **Step 3: Atomic Istio VirtualService Cutover:**
   A single declarative update is applied to the Istio VirtualService:
   ```yaml
   http:
     - route:
         - destination: { host: novapay-backend, subset: blue }
           weight: 0
         - destination: { host: novapay-backend, subset: green }
           weight: 100
   ```
   Traffic switches instantaneously at the Envoy proxy layer without dropping TCP connections.
4. **Step 4: Graceful Connection Draining:**
   * The `blue` pods are signaled to stop accepting new HTTP/gRPC requests.
   * In-flight requests are permitted up to **60 seconds** to complete normally.
   * Long-running payment settlement batch jobs receive an extended **5-minute drain window**.
5. **Step 5: Standby Idle State:**
   The `blue` environment remains running in standby for 60 minutes. If unexpected anomalies occur, rollback to `blue` executes in **< 10 seconds** by resetting weights.

---

## 4. Progressive 4-Phase Canary Strategy

For routine feature releases, NovaPay routes a small percentage of real customer traffic to the new version, escalating only when statistical thresholds are satisfied.

### Rollout Progression Schedule

| Phase | Traffic Weight (Green) | Observation Window | Statistical Promotion Criteria | Rollback Condition |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1** | **10%** | 5 Minutes | Welch's t-test p-value > 0.05; Error Rate < 0.10% | HTTP 5xx > 1.0% or p99 > 300ms |
| **Phase 2** | **25%** | 5 Minutes | Chi-squared test confirms baseline error proportion | Error Rate > 1.5% |
| **Phase 3** | **50%** | 5 Minutes | Resource saturation (CPU/Mem/DB pool) within ±5% | Connection pool > 80% |
| **Phase 4** | **100% (Cutover)** | Permanent | Blue pods drained gracefully (60s window) | Catastrophic failure |

---

## 5. Statistical Promotion Analysis & Mathematics

Automated canary progression is driven by rigorous inferential statistics rather than arbitrary heuristic checks.

### 1. Latency Analysis: Welch's t-Test
Because latency sample variances between the existing baseline and the new release may differ, Welch's t-test is applied:

$$t = \frac{\bar{X}_{\text{canary}} - \bar{X}_{\text{baseline}}}{\sqrt{\frac{s_{\text{canary}}^2}{N_{\text{canary}}} + \frac{s_{\text{baseline}}^2}{N_{\text{baseline}}}}}$$

Degrees of freedom ($\nu$) are approximated via the Welch–Satterthwaite equation:

$$\nu \approx \frac{\left(\frac{s_1^2}{N_1} + \frac{s_2^2}{N_2}\right)^2}{\frac{(s_1^2 / N_1)^2}{N_1 - 1} + \frac{(s_2^2 / N_2)^2}{N_2 - 1}}$$

* **Promotion Rule:** The canary proceeds only if $|t| < t_{\text{critical}}$ at the **95% Confidence Interval** ($\alpha = 0.05$). If $t \ge t_{\text{critical}}$ and $\bar{X}_{\text{canary}} > \bar{X}_{\text{baseline}}$, an automated performance regression is flagged and the canary is rolled back.

### 2. Error Rate Analysis: Chi-Squared Test ($\chi^2$)
To evaluate whether an observed increase in HTTP 5xx errors is statistically significant or random variance:

$$\chi^2 = \sum \frac{(O - E)^2}{E}$$

Where $O$ is the observed failure count in the canary sample, and $E$ is the expected failure count based on the historical 7-day baseline rate.
* **Promotion Rule:** If $\chi^2$ exceeds the critical value for 1 degree of freedom ($3.841$ at $p = 0.05$), the canary is immediately halted.

---

## 6. Long-Running Transaction & Payment Draining
Banking systems process asynchronous transaction flows (e.g. IMPS payment settlements with NPCI switch networks) that cannot be abruptly terminated:
* **Kubernetes `preStop` Hook:** Executed before `SIGTERM`. Calls `/actuator/service-registry/deregister` and sleeps 15s to allow external load balancers to remove the pod from endpoint routing tables.
* **Spring Boot Graceful Shutdown:** `server.shutdown: graceful` configured with `spring.lifecycle.timeout-per-shutdown-phase: 30s`.
* **Idempotency Guarantee:** All transactions are protected by unique `idempotency_key` records stored in PostgreSQL. If a client retries due to a network timeout during pod recycling, the engine returns the previously committed result without double charging.

---

## 7. Cross-Reference & Deliverable Alignment
* Pipeline CI Integration: See [Deliverable 1: Architecture](../01-pipeline-architecture/architecture.md)
* Automated Rollback Triggers: See [Deliverable 6: Rollback Specification](../06-rollback-specification/rollback-specification.md)
* Real-Time Observability: See [Deliverable 8: Observability](../08-observability/observability.md)
* Runbook Procedures: See [Deliverable 7: Runbook](../07-runbook-playbook/runbook-playbook.md)

---

## 8. AI Assistance Attribution Block

* **Assessment Reference:** Part D, Day 14 (Page 40).
* **AI Tool Utilized:** Gemini 3.8 High (Antigravity IDE pair-programming assistant).
* **Assistance Scope:** Drafting deployment topology documentation, statistical canary testing formulas (Welch's t-test, Chi-squared), and Istio VirtualService traffic splitting manifests.
* **Engineering Review & Verification:** Statistical formulas, connection draining policies, and idempotency guarantees were reviewed and verified by Love Kumar (DevOps Lead). Live cluster routing remains an architectural specification.
