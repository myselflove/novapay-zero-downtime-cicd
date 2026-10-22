package kubernetes.admission

import rego.v1

# Deny containers without CPU and Memory limits (Prevents Noisy Neighbor DOS)
deny contains msg if {
    input.request.kind.kind == "Pod"
    some container in input.request.object.spec.containers
    not container.resources.limits.memory
    msg := sprintf("RESOURCE LIMIT VIOLATION: Memory limit is mandatory on container '%v'", [container.name])
}

deny contains msg if {
    input.request.kind.kind == "Pod"
    some container in input.request.object.spec.containers
    not container.resources.limits.cpu
    msg := sprintf("RESOURCE LIMIT VIOLATION: CPU limit is mandatory on container '%v'", [container.name])
}

deny contains msg if {
    input.request.kind.kind == "Deployment"
    some container in input.request.object.spec.template.spec.containers
    not container.resources.limits.memory
    msg := sprintf("RESOURCE LIMIT VIOLATION: Deployment '%v' container '%v' must specify memory limit", [input.request.object.metadata.name, container.name])
}
