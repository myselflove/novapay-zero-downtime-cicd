package kubernetes.admission

import rego.v1

# PCI-DSS v4.0 Requirement 6.4 & 6.5 Enforcement
# Containers must run as non-root user with read-only root filesystems

deny contains msg if {
    input.request.kind.kind == "Pod"
    some container in input.request.object.spec.containers
    container.securityContext.runAsNonRoot != true
    msg := sprintf("PCI-DSS NON-CONFORMANCE: Container '%v' must set securityContext.runAsNonRoot to true", [container.name])
}

deny contains msg if {
    input.request.kind.kind == "Pod"
    some container in input.request.object.spec.containers
    container.securityContext.readOnlyRootFilesystem != true
    msg := sprintf("PCI-DSS NON-CONFORMANCE: Container '%v' must set readOnlyRootFilesystem to true", [container.name])
}

deny contains msg if {
    input.request.kind.kind == "Pod"
    some container in input.request.object.spec.containers
    container.securityContext.allowPrivilegeEscalation == true
    msg := sprintf("PCI-DSS NON-CONFORMANCE: Container '%v' allows privilege escalation", [container.name])
}
