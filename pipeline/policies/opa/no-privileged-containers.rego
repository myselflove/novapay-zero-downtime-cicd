package kubernetes.admission

import rego.v1

# Deny containers running in privileged mode (PCI-DSS Req 6.4, RBI Section 5.1)
deny contains msg if {
    input.request.kind.kind == "Pod"
    some container in input.request.object.spec.containers
    container.securityContext.privileged == true
    msg := sprintf("SECURITY VIOLATION [PCI-DSS 6.4]: Privileged container '%v' is strictly prohibited in NovaPay CDE", [container.name])
}

deny contains msg if {
    input.request.kind.kind == "Deployment"
    some container in input.request.object.spec.template.spec.containers
    container.securityContext.privileged == true
    msg := sprintf("SECURITY VIOLATION [PCI-DSS 6.4]: Deployment '%v' contains privileged container '%v'", [input.request.object.metadata.name, container.name])
}
