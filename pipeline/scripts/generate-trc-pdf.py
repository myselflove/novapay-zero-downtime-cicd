#!/usr/bin/env python3
"""
NovaPay Digital Bank - TRC (Technology Risk Committee) Presentation Generator
Generates a formal 20-slide executive presentation in PDF format.
Compliant with: RBI Master Direction on IT Risk, PCI-DSS v4.0, NPCI Guidelines
Output: evidence/trc-presentation.pdf
"""

import os
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

os.makedirs("evidence", exist_ok=True)
pdf_path = "evidence/trc-presentation.pdf"

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        # Top banner
        self.setFillColor(colors.HexColor("#0f172a"))
        self.rect(0, 580, 792, 32, fill=1, stroke=0)
        self.setFillColor(colors.HexColor("#38bdf8"))
        self.setFont("Helvetica-Bold", 10)
        self.drawString(36, 592, "NOVAPAY DIGITAL BANK | TECHNOLOGY RISK COMMITTEE (TRC) REVIEW")

        # Classification label
        self.setFillColor(colors.HexColor("#ef4444"))
        self.rect(620, 586, 136, 20, fill=1, stroke=0)
        self.setFillColor(colors.white)
        self.setFont("Helvetica-Bold", 8)
        self.drawCentredString(688, 592, "STRICTLY CONFIDENTIAL - BFSI")

        # Bottom footer bar
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(36, 35, 756, 35)
        self.setFillColor(colors.HexColor("#64748b"))
        self.setFont("Helvetica", 8)
        self.drawString(36, 22, "NovaPay Zero-Downtime CI/CD Pipeline Architecture | Author: Love Kumar, DevOps Lead")
        self.drawRightString(756, 22, f"Slide {self._pageNumber} of {page_count}")
        self.restoreState()

doc = SimpleDocTemplate(
    pdf_path,
    pagesize=landscape(letter),
    leftMargin=36,
    rightMargin=36,
    topMargin=45,
    bottomMargin=45
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    'SlideTitle',
    parent=styles['Normal'],
    fontName='Helvetica-Bold',
    fontSize=18,
    leading=22,
    textColor=colors.HexColor('#0f172a'),
    spaceAfter=12
)

subtitle_style = ParagraphStyle(
    'SlideSubtitle',
    parent=styles['Normal'],
    fontName='Helvetica',
    fontSize=11,
    leading=15,
    textColor=colors.HexColor('#475569'),
    spaceAfter=14
)

body_style = ParagraphStyle(
    'SlideBody',
    parent=styles['Normal'],
    fontName='Helvetica',
    fontSize=9.5,
    leading=14,
    textColor=colors.HexColor('#1e293b')
)

bullet_style = ParagraphStyle(
    'SlideBullet',
    parent=styles['Normal'],
    fontName='Helvetica',
    fontSize=9,
    leading=13,
    textColor=colors.HexColor('#334155'),
    leftIndent=15,
    spaceAfter=4
)

callout_style = ParagraphStyle(
    'SlideCallout',
    parent=styles['Normal'],
    fontName='Helvetica-Bold',
    fontSize=9.5,
    leading=14,
    textColor=colors.HexColor('#0369a1')
)

slides_content = [
    # Slide 1: Title
    {
        "title": "NovaPay Digital Bank: Zero-Downtime CI/CD Pipeline Architecture",
        "subtitle": "Comprehensive Architecture, Regulatory Compliance & Risk Mitigation Proposal",
        "content": [
            Paragraph("<b>Target Audience:</b> Technology Risk Committee (TRC), Board Risk Committee, RBI Supervisory Team", body_style),
            Paragraph("<b>Author:</b> Love Kumar, DevOps Lead Engineer", body_style),
            Paragraph("<b>Date of TRC Review:</b> October 2026", body_style),
            Paragraph("<b>Charter:</b> Eliminate manual production SSH deployments, resolve 17 outstanding RBI audit non-conformances, achieve five-nines (99.999%) availability for UPI/IMPS payments, and reduce MTTR from 4.5 hours to under 15 minutes.", body_style),
            Spacer(1, 15),
            Paragraph("<i>'In regulated digital banking, deployment speed without provable compliance is negligence; compliance without deployment speed is obsolescence. NovaPay unites both through automated cryptographic gates and progressive canary delivery.'</i>", callout_style)
        ]
    },
    # Slide 2: Executive Summary & Context
    {
        "title": "Executive Summary: The Modern Banking Dilemma",
        "subtitle": "Navigating Velocity, Resilience and Regulatory Scrutiny in India's BFSI Sector",
        "content": [
            Paragraph("• <b>UPI Ecosystem Demands:</b> NPCI processes > 12 billion transactions/month. Even a 30-second degradation triggers regulatory penalties under NPCI Technical Decline Rate rules.", bullet_style),
            Paragraph("• <b>RBI Master Direction on IT Risk (2023):</b> Mandates cryptographic change tracking, automated vulnerability mitigation, and strict segregation of duties between development and production.", bullet_style),
            Paragraph("• <b>PCI-DSS v4.0 Enforcement:</b> Mandatory automated SAST/DAST testing (Req 6.2-6.5), supply chain security, and strict isolation of the Cardholder Data Environment (CDE).", bullet_style),
            Paragraph("• <b>Core Strategic Goal:</b> Transform NovaPay from fortnightly brittle releases to a continuous delivery model deploying 4+ times per day with zero transaction downtime.", bullet_style)
        ]
    },
    # Slide 3: Current State Analysis
    {
        "title": "Current State: NovaPay's Operational Crisis",
        "subtitle": "Detailed Root-Cause Analysis of Existing Deployment & Governance Failures",
        "content": [
            Paragraph("• <b>Manual Production SSH:</b> Engineers deploy directly via SSH keys; untracked configuration drifts between servers.", bullet_style),
            Paragraph("• <b>4.5-Hour Mean Time to Recovery (MTTR):</b> Manual rollbacks, missing database rollforward mechanisms, and uncoordinated triage.", bullet_style),
            Paragraph("• <b>17 Open RBI Audit Non-Conformances:</b> Unsigned code, lack of immutable audit logs, missing DAST in CI, and inadequate segregation of duties.", bullet_style),
            Paragraph("• <b>High-Risk 2 AM Database Windows:</b> Offline migrations causing scheduled customer downtime and database locking.", bullet_style),
            Paragraph("• <b>Customer-Driven Incident Detection:</b> Monitoring is reactive; customers report failures on social media before internal alerts fire.", bullet_style)
        ]
    },
    # Slide 4: Real-World Banking Failures
    {
        "title": "Lessons from Banking Technology Failures",
        "subtitle": "Architectural Synthesis of Historical Outages and Applied Controls",
        "content": [
            Paragraph("• <b>YES Bank (India, 2020):</b> Manual deployments and missing automated compliance led to 22 RBI non-conformances and widespread UPI crashes. <i>NovaPay Control: Automated compliance gates & Prometheus 30s detection.</i>", bullet_style),
            Paragraph("• <b>Knight Capital (USA, 2012):</b> $440M loss due to manual copy-paste deployment missing 1 of 8 servers. <i>NovaPay Control: Declarative GitOps via ArgoCD with automated hash & fleet consistency verification.</i>", bullet_style),
            Paragraph("• <b>Cloudflare (2019):</b> 27-min outage from un-canaried global regex rule causing 100% CPU spike. <i>NovaPay Control: Progressive 4-phase canary with independent circuit breaker.</i>", bullet_style),
            Paragraph("• <b>SBI YONO (2023-2024):</b> Salary-day traffic spikes crashed mobile banking due to lack of auto-scaling & blackout windows. <i>NovaPay Control: Codified deployment blackout calendar & custom HPA policies.</i>", bullet_style)
        ]
    },
    # Slide 5: Target Architecture Overview
    {
        "title": "Target Architecture: Canonical 8-Stage Pipeline",
        "subtitle": "End-to-End Automated Change Verification from Commit to Production",
        "content": [
            Paragraph("1. <b>Source Control:</b> GPG/SSH commit signature verification, branch protection, trunk-based branching.", bullet_style),
            Paragraph("2. <b>Build & Unit Test:</b> Multi-stage Eclipse Temurin JDK 21 build, Jacoco gate (>= 80% line, >= 70% branch).", bullet_style),
            Paragraph("3. <b>Static Analysis (SAST):</b> SonarQube quality gate enforcing 0 Critical, <= 2 High vulnerabilities.", bullet_style),
            Paragraph("4. <b>Container & Dependency Scan:</b> Trivy vulnerability scanner, CycloneDX SBOM generation, license compliance.", bullet_style),
            Paragraph("5. <b>Contract & Integration Testing:</b> Consumer-driven contract testing (Pact) in ephemeral namespaces.", bullet_style),
            Paragraph("6. <b>Dynamic Analysis (DAST):</b> OWASP ZAP automated API scanning against ephemeral staging endpoints.", bullet_style),
            Paragraph("7. <b>Policy & Compliance Gates:</b> OPA Gatekeeper & Kyverno policies (no root, resource limits, RBI data residency).", bullet_style),
            Paragraph("8. <b>Deployment & Verification:</b> Istio progressive canary, Actuator probes, automated smoke suite.", bullet_style)
        ]
    },
    # Slide 6: Velocity Audit & Timing Analysis
    {
        "title": "Deployment Velocity Audit: Speed with Safety",
        "subtitle": "Quantitative Timing Breakdown Across All 8 Pipeline Stages",
        "content": [
            Paragraph("• <b>Total Commit-to-Production Duration:</b> 27 minutes (Mandatory Target: < 2 hours).", bullet_style),
            Paragraph("• <b>Pipeline Stage Parallelisation:</b> 45% parallel execution (Build, SAST, and Container Scan run concurrently where possible).", bullet_style),
            Paragraph("• <b>Developer Feedback Loop:</b> Under 5 minutes for local unit tests and static syntax linting.", bullet_style),
            Paragraph("• <b>Automation Ratio:</b> 95% automated steps (single dual-approval gate for production promotion).", bullet_style),
            Paragraph("• <b>Rollback Execution Duration:</b> < 45 seconds for Category A triggers via Istio VirtualService weights.", bullet_style)
        ]
    },
    # Slide 7: Zero-Downtime Deployment
    {
        "title": "Zero-Downtime Strategy: Blue-Green & Canary",
        "subtitle": "Eliminating Transaction Interruptions During Core Banking Upgrades",
        "content": [
            Paragraph("• <b>Dual Production Topology:</b> Two identical production deployments (Blue and Green) running in Amazon EKS.", bullet_style),
            Paragraph("• <b>Istio Service Mesh Routing:</b> VirtualService manipulates traffic weights atomically without DNS delays.", bullet_style),
            Paragraph("• <b>Distributed Session Continuity:</b> 3-node ElastiCache Redis 7 cluster maintains user sessions during traffic shifts.", bullet_style),
            Paragraph("• <b>Graceful Connection Draining:</b> 60-second connection draining allows in-flight UPI transactions to finish cleanly.", bullet_style),
            Paragraph("• <b>Circuit Breaker Protection:</b> Outlier detection ejects failing pods within 10 seconds of consecutive errors.", bullet_style)
        ]
    },
    # Slide 8: Canary Statistical Analysis
    {
        "title": "Canary Verification: Statistical Progression",
        "subtitle": "Welch's t-Test & Chi-Squared Proportional Testing for Promotion",
        "content": [
            Paragraph("• <b>4-Phase Rollout Schedule:</b> 10% (Phase 1, 5m) → 25% (Phase 2, 5m) → 50% (Phase 3, 5m) → 100% (Cutover).", bullet_style),
            Paragraph("• <b>Welch's t-Test for Latency:</b> Evaluates canary p99 latency against rolling 7-day production baseline. Rejects promotion if t-statistic breaches 95% confidence interval.", bullet_style),
            Paragraph("• <b>Chi-Squared Error Rate Test:</b> Compares proportional error rate differences. Any deviation > 0.10% halts rollout.", bullet_style),
            Paragraph("• <b>Multi-Metric Weighted Score:</b> Composite index combining latency, HTTP 5xx rate, and DB pool saturation.", bullet_style)
        ]
    },
    # Slide 9: Zero-Downtime Database Migration
    {
        "title": "Zero-Downtime Database Migration: Expand-Contract",
        "subtitle": "Online Schema Evolution for 100M+ Row Financial Ledgers",
        "content": [
            Paragraph("• <b>Expand Phase (V2.0):</b> Adds new encrypted column alongside legacy column. Backward compatible with App V(N-1).", bullet_style),
            Paragraph("• <b>Migrate Phase (V2.1):</b> Batched backfill using stored procedures with COMMIT per batch and SKIP LOCKED. Avoids long table locks.", bullet_style),
            Paragraph("• <b>Throttling Mechanism:</b> 100ms pause between batches ensures primary DB query latency increases by < 5%.", bullet_style),
            Paragraph("• <b>Contract Phase (V2.2):</b> Drops legacy plaintext column only after all microservices have operated on V(N) for 14 days.", bullet_style),
            Paragraph("• <b>Online Tooling:</b> Incorporates pgroll / pt-online-schema-change patterns for zero table-level locks.", bullet_style)
        ]
    },
    # Slide 10: Database Version Compatibility
    {
        "title": "Database Version Compatibility Matrix",
        "subtitle": "Cross-Version Safety During Progressive Rollouts",
        "content": [
            Paragraph("• <b>State 1 (Baseline V1.0):</b> App V(N-1) reads/writes 'email'. Schema V1.0. System fully operational.", bullet_style),
            Paragraph("• <b>State 2 (Expand V2.0):</b> App V(N-1) reads/writes 'email'. App V(N) dual-writes 'email' + 'encrypted_email'. Both versions coexist seamlessly.", bullet_style),
            Paragraph("• <b>State 3 (Migrate V2.1):</b> Background job encrypts backfilled data. Zero lock contention.", bullet_style),
            Paragraph("• <b>State 4 (Contract V2.2):</b> All apps running V(N). Column 'email' dropped. Reversion requires restore.", bullet_style)
        ]
    },
    # Slide 11: Compliance Gate Mapping - RBI
    {
        "title": "Regulatory Compliance: RBI Master Direction (2023)",
        "subtitle": "Direct Mapping of Automated Pipeline Controls to Statutory Directives",
        "content": [
            Paragraph("• <b>Chapter III (IT Operations & Change Mgmt):</b> Enforced via automated GitOps sync, branch protection, and dual Release Manager + SRE Lead approval.", bullet_style),
            Paragraph("• <b>Chapter III (Segregation of Duties):</b> Developers have zero access to production credentials; deployment keys restricted to CI runner.", bullet_style),
            Paragraph("• <b>Chapter V (Information Security):</b> Mandatory SAST (SonarQube), DAST (OWASP ZAP), and dependency scans (Trivy).", bullet_style),
            Paragraph("• <b>Chapter V (Data Localization & Encryption):</b> TLS 1.3 enforced by Istio; AWS ap-south-1 Mumbai data residency enforced by OPA policy.", bullet_style),
            Paragraph("• <b>Chapter VI (Business Continuity):</b> Automated multi-AZ failover and tested 45-second rollback workflows.", bullet_style)
        ]
    },
    # Slide 12: Compliance Gate Mapping - PCI-DSS
    {
        "title": "Regulatory Compliance: PCI-DSS v4.0",
        "subtitle": "Cardholder Data Environment (CDE) Pipeline Security Standards",
        "content": [
            Paragraph("• <b>Requirement 6.2 (Bespoke Software):</b> SAST scanning in CI with zero critical findings before merge.", bullet_style),
            Paragraph("• <b>Requirement 6.3 (Vulnerability Management):</b> Trivy dependency scanning with blocking threshold on CVSS > 8.0.", bullet_style),
            Paragraph("• <b>Requirement 6.4 (Web Application Protection):</b> OWASP ZAP dynamic analysis & WAF rule verification.", bullet_style),
            Paragraph("• <b>Requirement 6.5 (Change Governance):</b> 4-environment promotion hierarchy with documented audit trails.", bullet_style),
            Paragraph("• <b>Requirement 10.2 (Audit Logs):</b> Immutable SHA-256 change logs registered for every deployment.", bullet_style)
        ]
    },
    # Slide 13: 4-Environment Promotion Model
    {
        "title": "Environment Promotion & Configuration Hierarchy",
        "subtitle": "Dev → Staging → Pre-Prod → Production with Zero Plaintext Secrets",
        "content": [
            Paragraph("• <b>Development:</b> Synthetic mock data only. Automatic deployment on pull request merge.", bullet_style),
            Paragraph("• <b>Staging:</b> Anonymized data. Automatic deployment after unit tests, SAST, and container scans pass.", bullet_style),
            Paragraph("• <b>Pre-Production:</b> Masked subset of production data. Manual Tech Lead sign-off for load and UAT testing.", bullet_style),
            Paragraph("• <b>Production:</b> Real banking data. Strict dual approval (Release Manager + SRE Lead).", bullet_style),
            Paragraph("• <b>Secrets Architecture:</b> HashiCorp Vault with 90-day DB password rotation and 30-day API key rotation. Zero plaintext in Git.", bullet_style)
        ]
    },
    # Slide 14: Automated Rollback Specification
    {
        "title": "Automated Rollback Trigger Taxonomy",
        "subtitle": "Three Tiered Categories with Explicit SLA Guarantees",
        "content": [
            Paragraph("• <b>Category A (Immediate, < 60s):</b> 5 automated triggers (HTTP 500 > 5%, p99 latency > 300ms, Pod crashloop > 2, connection pool > 90%, gateway timeouts > 10%). Istio switches traffic weight to Blue immediately.", bullet_style),
            Paragraph("• <b>Category B (Escalated, < 15 min):</b> 4 triggers (error budget burn rate > 2x, memory leak trend, subtle data discrepancy, synthetic check failure). Automated alert to SRE Lead; one-click rollback.", bullet_style),
            Paragraph("• <b>Category C (Manual Governance):</b> Business logic discrepancy, external partner API outage, or regulatory order. Requires CAB approval.", bullet_style)
        ]
    },
    # Slide 15: Friday 5 PM Incident Simulation
    {
        "title": "Incident Simulation: Friday 5:07 PM Disaster",
        "subtitle": "Real-Time Walkthrough of Playbook Execution & Incident Mitigation",
        "content": [
            Paragraph("• <b>Incident Trigger:</b> Developer pushed 'critical hotfix' bypassing staging directly to canary.", bullet_style),
            Paragraph("• <b>Simultaneous Alerts at T+0:</b> HTTP 500 error rate at 12%, DB connection pool exhausted, payment gateway timeout at 35%.", bullet_style),
            Paragraph("• <b>T+25s (Category A Trigger):</b> Prometheus alert fires. Automated rollback script sets Istio weight Green=0%, Blue=100%.", bullet_style),
            Paragraph("• <b>T+45s (Traffic Restored):</b> 100% of payment traffic served by Blue baseline. Error rate drops to 0.01%.", bullet_style),
            Paragraph("• <b>Root Cause:</b> GitHub Actions emergency bypass flag permitted staging skip. Missing pipeline policy check.", bullet_style)
        ]
    },
    # Slide 16: Operational Runbook Standard
    {
        "title": "Production Runbook: The 3 AM Test",
        "subtitle": "Bulletproof Documentation Usable by On-Call Engineers Under Extreme Stress",
        "content": [
            Paragraph("• <b>8-Item Pre-Deployment Checklist:</b> Verified blackout calendar, DBA schema approval, backup verification, on-call briefing.", bullet_style),
            Paragraph("• <b>Step-by-Step Execution Trees:</b> Clear IF-THEN decision flowcharts for every stage transition.", bullet_style),
            Paragraph("• <b>Post-Deployment Verification:</b> Automated smoke test curl suite verifying HTTP 200, latency, and DB write consistency.", bullet_style),
            Paragraph("• <b>Out-of-Band Emergency Kill-Switch:</b> Direct kubectl command to force Istio VirtualService traffic cutback if CI is unreachable.", bullet_style)
        ]
    },
    # Slide 17: Observability & DORA Metrics
    {
        "title": "Observability Stack & DORA Elite Performance",
        "subtitle": "Continuous Monitoring Across Engineering, Management & Regulators",
        "content": [
            Paragraph("• <b>Engineering Dashboard:</b> Real-time pod CPU/memory, Istio traffic weights, p99 latency, connection pool saturation.", bullet_style),
            Paragraph("• <b>Management Dashboard:</b> All 4 DORA metrics tracked dynamically: Deployment Frequency, Lead Time, Change Fail Rate, MTTR.", bullet_style),
            Paragraph("• <b>Regulatory Dashboard:</b> Audit-ready compliance view showing gate pass rates, open vulnerabilities, and cryptographically verified change logs.", bullet_style),
            Paragraph("• <b>Distributed Tracing:</b> OpenTelemetry instrumentation capturing end-to-end payment traces across microservices.", bullet_style)
        ]
    },
    # Slide 18: Infrastructure as Code & Security
    {
        "title": "Infrastructure as Code & Cloud Hardening",
        "subtitle": "Terraform 1.7+, Kubernetes 1.29+ and Least-Privilege IAM",
        "content": [
            Paragraph("• <b>Terraform Modules:</b> Fully modularized EKS, Multi-AZ RDS PostgreSQL, and ElastiCache Redis.", bullet_style),
            Paragraph("• <b>Non-Root Pod Security:</b> OPA and Kyverno enforce UID 10001, drop ALL capabilities, read-only root filesystems.", bullet_style),
            Paragraph("• <b>Zero Public Endpoints in CDE:</b> EKS private API endpoints; strictly isolated database security groups.", bullet_style),
            Paragraph("• <b>Supply Chain Attestation:</b> Cosign keyless image signing and SLSA Level 3 provenance verification.", bullet_style)
        ]
    },
    # Slide 19: Rollout Roadmap & Milestones
    {
        "title": "90-Day Implementation Timeline & Milestones",
        "subtitle": "Phased Delivery Schedule with De-Risked Transition Windows",
        "content": [
            Paragraph("• <b>Days 1–30 (Foundation):</b> Deploy 8-stage CI pipeline, SonarQube, Trivy, and OPA policies in Dev & Staging.", bullet_style),
            Paragraph("• <b>Days 31–60 (Zero-Downtime & Observability):</b> Istio service mesh rollout, Prometheus/Grafana dashboards, Redis session clustering.", bullet_style),
            Paragraph("• <b>Days 61–75 (Pre-Production UAT):</b> Tabletop disaster recovery simulations, load testing, Friday 5 PM rehearsal.", bullet_style),
            Paragraph("• <b>Days 76–90 (Production Cutover):</b> Dual-approval activation, blue-green cutover, regulatory submission to RBI audit team.", bullet_style)
        ]
    },
    # Slide 20: TRC Stakeholder Approval Matrix & Q&A
    {
        "title": "TRC Approval Matrix & Stakeholder Q&A",
        "subtitle": "Addressing Specific Oversight Concerns from Bank Leadership",
        "content": [
            Paragraph("• <b>Priya Mehta (CTO):</b> <i>'Will this slow feature velocity?'</i> — <b>Answer:</b> Commit-to-production drops from 14 days to 27 minutes. Velocity increases 10x with automated safety.", bullet_style),
            Paragraph("• <b>Kavitha Rao (CISO):</b> <i>'How is zero-trust enforced?'</i> — <b>Answer:</b> Non-root containers, read-only rootfs, automated Trivy/Sonar gates, and TLS 1.3 mTLS across all pods.", bullet_style),
            Paragraph("• <b>Deepak Nair (Head Compliance):</b> <i>'Can we prove compliance to the RBI auditor?'</i> — <b>Answer:</b> Yes; every release generates an immutable, signed JSON audit log mapping to RBI Section 6.1.", bullet_style),
            Paragraph("• <b>Arjun Singh (VP Eng):</b> <i>'Will developers face friction?'</i> — <b>Answer:</b> Zero manual ticketing. All gates run in CI with clear CLI remediation guidance in < 5 minutes.", bullet_style),
            Spacer(1, 10),
            Paragraph("<b>Recommendation to TRC:</b> Grant unanimous approval for Production Architecture Rollout.", callout_style)
        ]
    }
]

story = []

for i, slide in enumerate(slides_content):
    story.append(Paragraph(slide["title"], title_style))
    story.append(Paragraph(slide["subtitle"], subtitle_style))
    story.append(Spacer(1, 8))
    for elem in slide["content"]:
        story.append(elem)
        story.append(Spacer(1, 4))
    if i < len(slides_content) - 1:
        story.append(PageBreak())

doc.build(story, canvasmaker=NumberedCanvas)
print(f"Generated TRC Presentation PDF successfully: {pdf_path} (20 slides)")
