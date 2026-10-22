#!/usr/bin/env bash
# NovaPay Master Quality Gate Runner (Bash)
set -eo pipefail

echo "=========================================================="
echo " NovaPay Digital Bank: Master Local Verification Suite"
echo " Author: Love Kumar (DevOps Lead)"
echo "=========================================================="

echo -e "\n[Gate 1/4] Running Java Backend Unit & Integration Tests..."
(cd app/novapay-backend && ./mvnw test)
echo "[PASS] Gate 1: Java tests and JaCoCo coverage verified."

echo -e "\n[Gate 2/4] Running Synthetic Statistical Canary Analysis..."
python pipeline/scripts/synthetic-canary-test.py --test-regression
echo "[PASS] Gate 2: Welch's t-test and Chi-squared regression engine passed."

if command -v helm &> /dev/null; then
  echo -e "\n[Gate 3/4] Linting and Rendering Helm Charts..."
  helm lint pipeline/helm/novapay
  helm template novapay-release pipeline/helm/novapay --values pipeline/helm/novapay/values-staging.yaml > /dev/null
  echo "[PASS] Gate 3: Helm chart lint and template passed."
else
  echo "[SKIP] Helm not installed locally. Skipping Gate 3."
fi

if command -v terraform &> /dev/null; then
  echo -e "\n[Gate 4/4] Validating Terraform Configurations..."
  terraform fmt -check -recursive pipeline/terraform/
  terraform -chdir=pipeline/terraform validate
  echo "[PASS] Gate 4: Terraform validation passed."
else
  echo "[SKIP] Terraform not installed locally. Skipping Gate 4."
fi

echo -e "\n=========================================================="
echo " All Local Verification Gates Finished Successfully!"
echo "=========================================================="
