package kubernetes.admission_test

import rego.v1
import data.kubernetes.admission

# 1. Privileged Container Tests
test_deny_privileged_pod if {
    test_input := {
        "request": {
            "kind": {"kind": "Pod"},
            "object": {
                "metadata": {"name": "malicious-pod"},
                "spec": {
                    "containers": [
                        {
                            "name": "attacker",
                            "securityContext": {"privileged": true}
                        }
                    ]
                }
            }
        }
    }
    count(admission.deny) > 0 with input as test_input
}

test_allow_unprivileged_pod if {
    test_input := {
        "request": {
            "kind": {"kind": "Pod"},
            "object": {
                "metadata": {
                    "name": "novapay-pod",
                    "labels": {"topology.kubernetes.io/region": "ap-south-1"}
                },
                "spec": {
                    "containers": [
                        {
                            "name": "novapay-backend",
                            "securityContext": {
                                "privileged": false,
                                "runAsNonRoot": true,
                                "readOnlyRootFilesystem": true,
                                "allowPrivilegeEscalation": false
                            },
                            "resources": {
                                "limits": {"cpu": "1000m", "memory": "1024Mi"}
                            }
                        }
                    ]
                }
            }
        }
    }
    count(admission.deny) == 0 with input as test_input
}

# 2. Resource Limit Tests
test_deny_missing_memory_limit if {
    test_input := {
        "request": {
            "kind": {"kind": "Pod"},
            "object": {
                "metadata": {
                    "name": "unlimited-pod",
                    "labels": {"topology.kubernetes.io/region": "ap-south-1"}
                },
                "spec": {
                    "containers": [
                        {
                            "name": "bad-app",
                            "securityContext": {
                                "runAsNonRoot": true,
                                "readOnlyRootFilesystem": true,
                                "allowPrivilegeEscalation": false
                            },
                            "resources": {
                                "limits": {"cpu": "500m"}
                            }
                        }
                    ]
                }
            }
        }
    }
    count(admission.deny) > 0 with input as test_input
}

# 3. Data Residency Tests (RBI)
test_deny_foreign_region if {
    test_input := {
        "request": {
            "kind": {"kind": "Pod"},
            "object": {
                "metadata": {
                    "name": "foreign-pod",
                    "labels": {"topology.kubernetes.io/region": "us-east-1"}
                },
                "spec": {
                    "containers": [
                        {
                            "name": "app",
                            "securityContext": {
                                "runAsNonRoot": true,
                                "readOnlyRootFilesystem": true,
                                "allowPrivilegeEscalation": false
                            },
                            "resources": {
                                "limits": {"cpu": "500m", "memory": "512Mi"}
                            }
                        }
                    ]
                }
            }
        }
    }
    count(admission.deny) > 0 with input as test_input
}
