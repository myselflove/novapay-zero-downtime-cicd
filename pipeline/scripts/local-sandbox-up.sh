#!/usr/bin/env bash
# NovaPay Local Kind & Istio Sandbox Launcher (Bash)
set -euo pipefail

echo "=========================================================="
echo " NovaPay Digital Bank: Local Sandbox Deployment Engine"
echo "=========================================================="

CLUSTER_NAME="novapay-sandbox"

# Verify prerequisites
for tool in docker kind kubectl helm; do
  if ! command -v "$tool" &> /dev/null; then
    echo "ERROR: Required tool '$tool' is not installed or not in PATH."
    exit 1
  fi
done

echo "1. Creating Kind Cluster '$CLUSTER_NAME'..."
cat <<EOF | kind create cluster --name "$CLUSTER_NAME" --config=-
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
  extraPortMappings:
  - containerPort: 30080
    hostPort: 8080
    protocol: TCP
  - containerPort: 30443
    hostPort: 8443
    protocol: TCP
EOF

echo "2. Setting up Namespace with Istio sidecar injection..."
kubectl create namespace novapay-system --dry-run=client -o yaml | kubectl apply -f -
kubectl label namespace novapay-system istio-injection=enabled --overwrite

echo "3. Building Local Docker Image..."
docker build -t ghcr.io/myselflove/novapay-zero-downtime-cicd/novapay-backend:local -f app/novapay-backend/Dockerfile app/novapay-backend

echo "4. Sideloading Container Image into Kind..."
kind load docker-image ghcr.io/myselflove/novapay-zero-downtime-cicd/novapay-backend:local --name "$CLUSTER_NAME"

echo "5. Installing NovaPay Helm Chart..."
helm upgrade --install novapay ./pipeline/helm/novapay \
  --namespace novapay-system \
  --values ./pipeline/helm/novapay/values-staging.yaml \
  --set image.repository=ghcr.io/myselflove/novapay-zero-downtime-cicd/novapay-backend \
  --set image.tag=local \
  --set image.pullPolicy=Never

echo "=========================================================="
echo " NovaPay Local Sandbox Deployment Complete!"
echo " Check pods:  kubectl get pods -n novapay-system"
echo " Check svc:   kubectl get svc -n novapay-system"
echo "=========================================================="
