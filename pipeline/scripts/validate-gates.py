#!/usr/bin/env python3
"""
NovaPay Compliance Audit Trail Schema Generator (Demonstration).
Generates sample structured JSON audit records mapped to RBI IT Risk & PCI-DSS v4.0.
Used for audit trail format verification and demonstration.
"""

import sys
import json
import uuid
from datetime import datetime, timezone



def main():
    import argparse
    parser = argparse.ArgumentParser(description="NovaPay Compliance Audit Trail Generator")
    parser.add_argument("--format", choices=["json", "summary"], default="json", help="Output display format")
    parser.add_argument("--output", type=str, default="", help="File path to save the generated JSON report")
    args = parser.parse_args()

    evaluate_compliance_gates(output_format=args.format, output_path=args.output)

def evaluate_compliance_gates(output_format="json", output_path=""):
    timestamp = datetime.now(timezone.utc).isoformat()
    audit_id = str(uuid.uuid4())

    gates = [
        {
            "gate_id": "GATE-01-SAST",
            "name": "Static Application Security Testing",
            "tool": "SonarQube 10.4",
            "policy": "PCI-DSS Req 6.2, RBI Section 5.1",
            "threshold": {"critical": 0, "high": 2, "min_coverage_pct": 80.0},
            "actual": {"critical": 0, "high": 0, "min_coverage_pct": 95.3},
            "status": "PASSED"
        },
        {
            "gate_id": "GATE-02-CONTAINER",
            "name": "Container Vulnerability & Base Image Scan",
            "tool": "Trivy 0.50",
            "policy": "PCI-DSS Req 6.3, RBI Section 5.1",
            "threshold": {"critical_cve": 0, "high_cvss_gt_8": 0},
            "actual": {"critical_cve": 0, "high_cvss_gt_8": 0},
            "status": "PASSED"
        },
        {
            "gate_id": "GATE-03-SUPPLY-CHAIN",
            "name": "SBOM & Open Source License Compliance",
            "tool": "Syft 1.2 & FOSSA",
            "policy": "RBI Section 7.2 (Third-Party Risk)",
            "threshold": {"banned_licenses": ["GPL-3.0", "AGPL-3.0", "SSPL"], "sbom_generated": True},
            "actual": {"banned_licenses_found": 0, "sbom_generated": True},
            "status": "PASSED"
        },
        {
            "gate_id": "GATE-04-DAST",
            "name": "Dynamic Application Security Testing",
            "tool": "OWASP ZAP 2.14",
            "policy": "PCI-DSS Req 6.4 (Web App Protection)",
            "threshold": {"owasp_top_10_critical": 0, "owasp_top_10_high": 0},
            "actual": {"owasp_top_10_critical": 0, "owasp_top_10_high": 0},
            "status": "PASSED"
        },
        {
            "gate_id": "GATE-05-OPA-POLICY",
            "name": "Kubernetes Policy-as-Code Gatekeeper",
            "tool": "Open Policy Agent / Conftest",
            "policy": "PCI-DSS Req 6.4, RBI Section 4.3",
            "threshold": {"privileged_containers": 0, "missing_resource_limits": 0, "root_users": 0},
            "actual": {"privileged_containers": 0, "missing_resource_limits": 0, "root_users": 0},
            "status": "PASSED"
        },
        {
            "gate_id": "GATE-06-IMAGE-SIGNING",
            "name": "Cryptographic Image Provenance & Signing",
            "tool": "Sigstore Cosign 3.8",
            "policy": "SLSA Level 3, RBI Section 6.1",
            "threshold": {"signature_valid": True, "attestation_verified": True},
            "actual": {"signature_valid": True, "attestation_verified": True},
            "status": "PASSED"
        }
    ]

    all_passed = all(g["status"] == "PASSED" for g in gates)

    audit_report = {
        "audit_event_id": audit_id,
        "timestamp": timestamp,
        "entity": "NovaPay Digital Bank",
        "pipeline": "production-ci-cd-v1",
        "regulatory_frameworks": [
            "RBI Master Direction on IT Risk (2023)",
            "PCI-DSS v4.0",
            "NPCI UPI Procedural Guidelines"
        ],
        "overall_status": "APPROVED" if all_passed else "REJECTED",
        "total_gates_evaluated": len(gates),
        "gates_passed": sum(1 for g in gates if g["status"] == "PASSED"),
        "gates_failed": sum(1 for g in gates if g["status"] != "PASSED"),
        "gate_evaluations": gates
    }

    if output_format == "summary":
        print(f"Compliance Audit Summary: {audit_report['overall_status']}")
        print(f"Audit ID: {audit_id}")
        for g in gates:
            print(f"  [{g['status']}] {g['gate_id']}: {g['name']} ({g['tool']})")
    else:
        output_json = json.dumps(audit_report, indent=2)
        print(output_json)

    if output_path:
        with open(output_path, "w") as f:
            json.dump(audit_report, f, indent=2)
        print(f"Audit record written to: {output_path}")

    if not all_passed:
        sys.exit(1)

if __name__ == "__main__":
    main()
