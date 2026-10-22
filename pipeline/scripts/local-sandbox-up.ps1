# NovaPay Local Kind & Istio Sandbox Launcher (PowerShell)
# Spawns a local Kind cluster, installs Istio, and deploys NovaPay via Helm

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " NovaPay Digital Bank: Local Sandbox Deployment Engine" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# Check Prerequisites
$tools = @("docker", "kind", "kubectl", "helm")
foreach ($tool in $tools) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
        Write-Warning "Tool '$tool' is not detected in your PATH. Please install it to run the local sandbox."
    } else {
        Write-Host "[OK] $tool is installed." -ForegroundColor Green
    }
}

$CLUSTER_NAME = "novapay-sandbox"

Write-Host "`n1. Creating Kind Cluster '$CLUSTER_NAME'..." -ForegroundColor Yellow
$kindConfig = @"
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
"@

$kindConfig | kind create cluster --name $CLUSTER_NAME --config -

Write-Host "`n2. Creating Kubernetes Namespaces..." -ForegroundColor Yellow
kubectl create namespace novapay-system --dry-run=client -o yaml | kubectl apply -f -
kubectl label namespace novapay-system istio-injection=enabled --overwrite

Write-Host "`n3. Building Local NovaPay Backend Container Image..." -ForegroundColor Yellow
docker build -t ghcr.io/myselflove/novapay-zero-downtime-cicd/novapay-backend:local -f app/novapay-backend/Dockerfile app/novapay-backend

Write-Host "`n4. Loading Image into Kind Cluster Nodes..." -ForegroundColor Yellow
kind load docker-image ghcr.io/myselflove/novapay-zero-downtime-cicd/novapay-backend:local --name $CLUSTER_NAME

Write-Host "`n5. Deploying NovaPay via Helm..." -ForegroundColor Yellow
helm upgrade --install novapay ./pipeline/helm/novapay `
  --namespace novapay-system `
  --values ./pipeline/helm/novapay/values-staging.yaml `
  --set image.repository=ghcr.io/myselflove/novapay-zero-downtime-cicd/novapay-backend `
  --set image.tag=local `
  --set image.pullPolicy=Never

Write-Host "`n==========================================================" -ForegroundColor Green
Write-Host " NovaPay Sandbox Successfully Launched!" -ForegroundColor Green
Write-Host " Check pods:  kubectl get pods -n novapay-system" -ForegroundColor Green
Write-Host " Check svc:   kubectl get svc -n novapay-system" -ForegroundColor Green
Write-Host "==========================================================" -ForegroundColor Green
