#!/usr/bin/env python3
"""
NovaPay Visual Diagram and Dashboard Wireframe Generator
Generates high-resolution PNGs and Draw.io XML sources for:
1. 8-Stage Canonical Pipeline Architecture
2. Zero-Downtime Blue-Green & Canary Deployment Topology
3. Engineering Real-Time Operations Wireframe
4. Management DORA Metrics Wireframe
5. Regulatory Compliance Wireframe
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs("docs/01-pipeline-architecture/diagrams", exist_ok=True)
os.makedirs("docs/02-deployment-strategies/diagrams", exist_ok=True)
os.makedirs("dashboards/mockups", exist_ok=True)

# ------------------------------------------------------------------------------
# 1. Pipeline Architecture Diagram (8 Stages)
# ------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(16, 8), dpi=300)
fig.patch.set_facecolor('#0d1117')
ax.set_facecolor('#0d1117')

stages = [
    ("Stage 1\nSource Control", "Signed Commit\nBranch Protect\n(1m)", "#1f6feb"),
    ("Stage 2\nBuild & Test", "JDK 21 Temurin\nJacoco >= 80%\n(4m)", "#238636"),
    ("Stage 3\nSAST Gate", "SonarQube\n0 Crit / <=2 High\n(3m)", "#8957e5"),
    ("Stage 4\nContainer Scan", "Trivy CVE\nCycloneDX SBOM\n(3m)", "#d29922"),
    ("Stage 5\nContract Tests", "Pact Contract\nEphemeral DB\n(4m)", "#2ea043"),
    ("Stage 6\nDAST Scan", "OWASP ZAP\nAPI Security\n(5m)", "#da3633"),
    ("Stage 7\nPolicy Gate", "OPA / Kyverno\nRBI / PCI-DSS\n(2m)", "#bc8cff"),
    ("Stage 8\nDeploy & Verify", "Istio Canary\nSmoke Probes\n(5m)", "#3fb950")
]

for i, (title, desc, color) in enumerate(stages):
    x = 0.5 + i * 1.8
    y = 3.5
    # Box
    rect = patches.FancyBboxPatch((x, y), 1.5, 1.8, boxstyle="round,pad=0.1",
                                  linewidth=2, edgecolor=color, facecolor='#161b22')
    ax.add_patch(rect)
    ax.text(x + 0.75, y + 1.3, title, color='#ffffff', fontsize=9, fontweight='bold', ha='center')
    ax.text(x + 0.75, y + 0.6, desc, color='#8b949e', fontsize=7.5, ha='center')

    # Arrow to next stage
    if i < len(stages) - 1:
        ax.annotate('', xy=(x + 1.8, y + 0.9), xytext=(x + 1.5, y + 0.9),
                    arrowprops=dict(arrowstyle="->", color='#58a6ff', lw=2))

# Failure paths
ax.annotate('Failure: Block & Slack Alert (<10s)', xy=(6.5, 2.2), xytext=(6.5, 3.2),
            color='#f85149', fontsize=10, fontweight='bold', ha='center',
            arrowprops=dict(arrowstyle="->", color='#f85149', lw=1.5, ls='--'))

# Annotations
ax.text(8.0, 6.2, "NovaPay Zero-Downtime 8-Stage Canonical CI/CD Pipeline Architecture",
        color='#58a6ff', fontsize=14, fontweight='bold', ha='center')
ax.text(8.0, 5.7, "Total Duration: ~27 minutes | Parallel Parallelisation: >45% | Developer Feedback: <5m",
        color='#c9d1d9', fontsize=10, ha='center')

ax.set_xlim(0, 15.5)
ax.set_ylim(1.5, 7.0)
ax.axis('off')
plt.tight_layout()
plt.savefig("docs/01-pipeline-architecture/diagrams/pipeline-architecture.png", bbox_inches='tight')
plt.close()

# ------------------------------------------------------------------------------
# 2. Deployment Topology Diagram (Blue-Green + Canary)
# ------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(15, 8), dpi=300)
fig.patch.set_facecolor('#0f172a')
ax.set_facecolor('#0f172a')

# Ingress / Gateway
ax.add_patch(patches.FancyBboxPatch((1, 3.2), 2.2, 1.6, boxstyle="round,pad=0.1", edgecolor='#38bdf8', facecolor='#1e293b'))
ax.text(2.1, 4.2, "Istio Ingress Gateway\n(TLS 1.3 Term)", color='#ffffff', fontsize=9, fontweight='bold', ha='center')
ax.text(2.1, 3.6, "UPI / Card Traffic", color='#94a3b8', fontsize=8, ha='center')

# VirtualService
ax.add_patch(patches.FancyBboxPatch((4.2, 3.0), 2.6, 2.0, boxstyle="round,pad=0.1", edgecolor='#a855f7', facecolor='#1e293b'))
ax.text(5.5, 4.3, "Istio VirtualService", color='#ffffff', fontsize=9, fontweight='bold', ha='center')
ax.text(5.5, 3.5, "Traffic Splitting:\nBlue: 90% | Green: 10%\nCircuit Breaker Active", color='#cbd5e1', fontsize=8, ha='center')

# Blue Deployment
ax.add_patch(patches.FancyBboxPatch((8, 4.5), 2.8, 1.8, boxstyle="round,pad=0.1", edgecolor='#3b82f6', facecolor='#1e293b'))
ax.text(9.4, 5.7, "Baseline: Blue Pods (v1.0)", color='#60a5fa', fontsize=9, fontweight='bold', ha='center')
ax.text(9.4, 4.9, "6 Pods Active | HPA\nShared Redis Sessions", color='#cbd5e1', fontsize=8, ha='center')

# Green Deployment
ax.add_patch(patches.FancyBboxPatch((8, 1.8), 2.8, 1.8, boxstyle="round,pad=0.1", edgecolor='#22c55e', facecolor='#1e293b'))
ax.text(9.4, 3.0, "Canary: Green Pods (v1.1)", color='#4ade80', fontsize=9, fontweight='bold', ha='center')
ax.text(9.4, 2.2, "6 Pods Ready (10% Traffic)\nStatistical Validation", color='#cbd5e1', fontsize=8, ha='center')

# Shared Database & Redis Layer
ax.add_patch(patches.FancyBboxPatch((12, 3.0), 2.5, 2.0, boxstyle="round,pad=0.1", edgecolor='#f59e0b', facecolor='#1e293b'))
ax.text(13.25, 4.3, "Shared Persistence", color='#fbbf24', fontsize=9, fontweight='bold', ha='center')
ax.text(13.25, 3.5, "Aurora PG 16 Multi-AZ\nElastiCache Redis 7\nExpand-Contract Schema", color='#cbd5e1', fontsize=8, ha='center')

# Connections
ax.annotate('', xy=(4.2, 4.0), xytext=(3.2, 4.0), arrowprops=dict(arrowstyle="->", color='#38bdf8', lw=2))
ax.annotate('90%', xy=(8.0, 5.4), xytext=(6.8, 4.4), arrowprops=dict(arrowstyle="->", color='#3b82f6', lw=2))
ax.annotate('10%', xy=(8.0, 2.7), xytext=(6.8, 3.6), arrowprops=dict(arrowstyle="->", color='#22c55e', lw=2))
ax.annotate('', xy=(12.0, 4.0), xytext=(10.8, 5.4), arrowprops=dict(arrowstyle="->", color='#f59e0b', lw=1.5))
ax.annotate('', xy=(12.0, 4.0), xytext=(10.8, 2.7), arrowprops=dict(arrowstyle="->", color='#f59e0b', lw=1.5))

ax.text(7.5, 7.2, "NovaPay Zero-Downtime Multi-AZ Blue-Green & Canary Deployment Architecture",
        color='#38bdf8', fontsize=13, fontweight='bold', ha='center')

ax.set_xlim(0.5, 15)
ax.set_ylim(1.0, 8.0)
ax.axis('off')
plt.tight_layout()
plt.savefig("docs/02-deployment-strategies/diagrams/deployment-topology.png", bbox_inches='tight')
plt.close()

# ------------------------------------------------------------------------------
# 3. Engineering Operations Dashboard Wireframe
# ------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(14, 8), dpi=250)
fig.patch.set_facecolor('#111827')
ax.set_facecolor('#111827')

# Panels
panels = [
    ("Istio Traffic Split", "Blue: 90% | Green: 10%\nState: Canary Active", 0.5, 4.5, 3.8, 2.5, '#3b82f6'),
    ("HTTP 5xx Error Rate", "0.02%\nThreshold: < 1.0%\nStatus: NORMAL", 4.8, 4.5, 3.8, 2.5, '#10b981'),
    ("p99 Latency (SLO < 300ms)", "42 ms\nMean: 38ms\nStatus: EXCELLENT", 9.1, 4.5, 3.8, 2.5, '#8b5cf6'),
    ("HikariCP DB Connection Pool", "24% Active\nPeak: 38%\nStatus: HEALTHY", 13.4, 4.5, 3.8, 2.5, '#06b6d4'),
    ("Canary Statistical Significance (Welch t-test)", "t-statistic: 1.0698 | p-value: 0.297 | No regression detected (95% CI)", 0.5, 1.2, 8.1, 2.8, '#f59e0b'),
    ("Active Rollback Automation Triggers", "Cat A (<60s): READY | Cat B (<15m): ARMED | Automated Rollback Engine: ON", 9.1, 1.2, 8.1, 2.8, '#ec4899')
]

for title, content, x, y, w, h, col in panels:
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15", edgecolor=col, facecolor='#1f2937', lw=1.8))
    ax.text(x + w/2, y + h - 0.5, title, color='#f9fafb', fontsize=10, fontweight='bold', ha='center')
    ax.text(x + w/2, y + h/2 - 0.2, content, color='#9ca3af', fontsize=9, ha='center')

ax.text(8.8, 7.5, "NovaPay Engineering - Real-Time Canary & Operations Wireframe", color='#60a5fa', fontsize=14, fontweight='bold', ha='center')
ax.set_xlim(0, 18)
ax.set_ylim(0.5, 8.2)
ax.axis('off')
plt.tight_layout()
plt.savefig("dashboards/mockups/engineering-dashboard-wireframe.png", bbox_inches='tight')
plt.close()

# ------------------------------------------------------------------------------
# 4. Management DORA Metrics Dashboard Wireframe
# ------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(14, 8), dpi=250)
fig.patch.set_facecolor('#111827')
ax.set_facecolor('#111827')

dora_panels = [
    ("Deployment Frequency", "4.2 / day\nBenchmark: Multiple/day\nElite Tier Target Met", 0.5, 4.5, 3.8, 2.5, '#10b981'),
    ("Lead Time for Changes", "27 minutes\nBenchmark: < 1 hour\nElite Tier Target Met", 4.8, 4.5, 3.8, 2.5, '#10b981'),
    ("Change Failure Rate", "1.8%\nBenchmark: < 5.0%\nElite Tier Target Met", 9.1, 4.5, 3.8, 2.5, '#10b981'),
    ("Mean Time to Recovery", "8.5 minutes\nBenchmark: < 15 min\nElite Tier Target Met", 13.4, 4.5, 3.8, 2.5, '#10b981'),
    ("Monthly Banking Uptime SLA", "99.9992% (Five-Nines Certified)\nOutage Minutes YTD: 2.1 min", 0.5, 1.2, 8.1, 2.8, '#3b82f6'),
    ("Commit-to-Production Velocity Audit", "Target < 2h: Achieved (27m)\nParallelisation: 45% (Score: 100/100)", 9.1, 1.2, 8.1, 2.8, '#8b5cf6')
]

for title, content, x, y, w, h, col in dora_panels:
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15", edgecolor=col, facecolor='#1f2937', lw=1.8))
    ax.text(x + w/2, y + h - 0.5, title, color='#f9fafb', fontsize=10, fontweight='bold', ha='center')
    ax.text(x + w/2, y + h/2 - 0.2, content, color='#9ca3af', fontsize=9, ha='center')

ax.text(8.8, 7.5, "NovaPay Management - Executive DORA Metrics & Velocity Wireframe", color='#34d399', fontsize=14, fontweight='bold', ha='center')
ax.set_xlim(0, 18)
ax.set_ylim(0.5, 8.2)
ax.axis('off')
plt.tight_layout()
plt.savefig("dashboards/mockups/management-dashboard-wireframe.png", bbox_inches='tight')
plt.close()

# ------------------------------------------------------------------------------
# 5. Regulatory Compliance Wireframe
# ------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(14, 8), dpi=250)
fig.patch.set_facecolor('#111827')
ax.set_facecolor('#111827')

reg_panels = [
    ("Automated Gate Pass Rate", "100.0%\nAll 6 Compliance Gates Passed\nZero Bypasses", 0.5, 4.5, 3.8, 2.5, '#10b981'),
    ("Critical / High CVEs", "0 Critical | 0 High\nCVSS > 8.0: NONE\nSupply Chain: CLEAN", 4.8, 4.5, 3.8, 2.5, '#10b981'),
    ("Audited Releases (RBI 6.1)", "100% Releases Audited\nImmutable Cryptographic Trail", 9.1, 4.5, 3.8, 2.5, '#3b82f6'),
    ("Active Risk Exceptions", "0 Active Exceptions\nNo Outstanding Non-Conformances", 13.4, 4.5, 3.8, 2.5, '#10b981'),
    ("RBI IT Risk Governance (Master Direction 2023)", "Chapter III (Ops): 100% | Chapter V (Sec): 100% | Chapter VI (DR): 100%", 0.5, 1.2, 8.1, 2.8, '#f59e0b'),
    ("PCI-DSS v4.0 Compliance Mapping", "Req 6.2 (SAST): PASS | Req 6.3 (CVE): PASS | Req 6.4 (DAST): PASS | Req 6.5 (Change): PASS", 9.1, 1.2, 8.1, 2.8, '#a855f7')
]

for title, content, x, y, w, h, col in reg_panels:
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15", edgecolor=col, facecolor='#1f2937', lw=1.8))
    ax.text(x + w/2, y + h - 0.5, title, color='#f9fafb', fontsize=10, fontweight='bold', ha='center')
    ax.text(x + w/2, y + h/2 - 0.2, content, color='#9ca3af', fontsize=9, ha='center')

ax.text(8.8, 7.5, "NovaPay Regulatory - Compliance & Audit Oversight Wireframe", color='#f59e0b', fontsize=14, fontweight='bold', ha='center')
ax.set_xlim(0, 18)
ax.set_ylim(0.5, 8.2)
ax.axis('off')
plt.tight_layout()
plt.savefig("dashboards/mockups/regulatory-dashboard-wireframe.png", bbox_inches='tight')
plt.close()

# Also create Draw.io XML source files for the diagrams
drawio_xml_pipeline = '''<mxfile host="app.diagrams.net">
  <diagram id="pipeline-arch" name="NovaPay CI/CD Pipeline">
    <mxGraphModel dx="1422" dy="794" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1169" pageHeight="827">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <mxCell id="2" value="Stage 1: Source Integrity (GPG)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#1f6feb;strokeColor=#58a6ff;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="40" y="200" width="120" height="60" as="geometry"/>
        </mxCell>
        <mxCell id="3" value="Stage 2: Build &amp; Test (Jacoco &gt;= 80%)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#238636;strokeColor=#3fb950;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="180" y="200" width="120" height="60" as="geometry"/>
        </mxCell>
        <mxCell id="4" value="Stage 3: SAST (SonarQube)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#8957e5;strokeColor=#bc8cff;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="320" y="200" width="120" height="60" as="geometry"/>
        </mxCell>
        <mxCell id="5" value="Stage 4: Container &amp; SBOM (Trivy)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#d29922;strokeColor=#e3b341;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="460" y="200" width="120" height="60" as="geometry"/>
        </mxCell>
        <mxCell id="6" value="Stage 5: Contract Tests (Pact)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#2ea043;strokeColor=#56d364;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="600" y="200" width="120" height="60" as="geometry"/>
        </mxCell>
        <mxCell id="7" value="Stage 6: DAST (OWASP ZAP)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#da3633;strokeColor=#f85149;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="740" y="200" width="120" height="60" as="geometry"/>
        </mxCell>
        <mxCell id="8" value="Stage 7: Compliance Policy (OPA)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#bc8cff;strokeColor=#d2a8ff;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="880" y="200" width="120" height="60" as="geometry"/>
        </mxCell>
        <mxCell id="9" value="Stage 8: Deploy &amp; Verify (Istio)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#3fb950;strokeColor=#7ee787;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="1020" y="200" width="120" height="60" as="geometry"/>
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open("docs/01-pipeline-architecture/diagrams/pipeline-architecture.drawio", "w") as f:
    f.write(drawio_xml_pipeline)

drawio_xml_deploy = '''<mxfile host="app.diagrams.net">
  <diagram id="deploy-topo" name="NovaPay Deployment Topology">
    <mxGraphModel dx="1422" dy="794" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1169" pageHeight="827">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        <mxCell id="10" value="Istio VirtualService (90% / 10%)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#a855f7;strokeColor=#c084fc;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="300" y="250" width="160" height="80" as="geometry"/>
        </mxCell>
        <mxCell id="11" value="Blue Pods (Production Stable)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#3b82f6;strokeColor=#60a5fa;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="540" y="180" width="160" height="70" as="geometry"/>
        </mxCell>
        <mxCell id="12" value="Green Pods (Canary Release)" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#22c55e;strokeColor=#4ade80;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="540" y="320" width="160" height="70" as="geometry"/>
        </mxCell>
        <mxCell id="13" value="Shared PostgreSQL 16 &amp; Redis 7" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#f59e0b;strokeColor=#fbbf24;fontColor=#ffffff;" vertex="1" parent="1">
          <mxGeometry x="780" y="250" width="180" height="80" as="geometry"/>
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open("docs/02-deployment-strategies/diagrams/deployment-topology.drawio", "w") as f:
    f.write(drawio_xml_deploy)

print("Generated all PNG diagrams, dashboard wireframes, and Draw.io XML sources!")
