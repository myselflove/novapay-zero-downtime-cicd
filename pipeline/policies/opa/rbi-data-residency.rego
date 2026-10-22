package kubernetes.admission

import rego.v1

# RBI Directive on Storage of Payment System Data (April 2018 / Master Direction 2023)
# Payment data processing must be geographically resident within Indian borders (ap-south-1)

valid_regions := {"ap-south-1", "mumbai", "hyderabad"}

deny contains msg if {
    input.request.kind.kind == "Pod"
    region := input.request.object.metadata.labels["topology.kubernetes.io/region"]
    not valid_regions[region]
    msg := sprintf("RBI REGULATORY BREACH: Pod '%v' scheduled outside Indian data residency boundaries: '%v'", [input.request.object.metadata.name, region])
}
