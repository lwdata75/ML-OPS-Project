# Deploy to Kubernetes cluster (PowerShell version)

param(
    [string]$Namespace = "mlops"
)

$ErrorActionPreference = "Stop"

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Deploying to Kubernetes" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

# Check if kubectl is available
try {
    kubectl version --client | Out-Null
} catch {
    Write-Host "❌ kubectl not found! Please install kubectl first." -ForegroundColor Red
    exit 1
}

# Check cluster connectivity
Write-Host "Checking cluster connectivity..." -ForegroundColor Yellow
try {
    kubectl cluster-info | Out-Null
    Write-Host "✅ Connected to Kubernetes cluster" -ForegroundColor Green
} catch {
    Write-Host "❌ Cannot connect to Kubernetes cluster!" -ForegroundColor Red
    Write-Host "Please ensure your cluster is running (Docker Desktop or Minikube)" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Cluster nodes:" -ForegroundColor Cyan
kubectl get nodes

Write-Host ""
Write-Host "Creating namespace..." -ForegroundColor Yellow
kubectl apply -f k8s/namespace.yaml

Write-Host ""
Write-Host "Applying ConfigMap..." -ForegroundColor Yellow
kubectl apply -f k8s/configmap.yaml

Write-Host ""
Write-Host "Deploying application..." -ForegroundColor Yellow
kubectl apply -f k8s/deployment.yaml

Write-Host ""
Write-Host "Creating services..." -ForegroundColor Yellow
kubectl apply -f k8s/service.yaml

Write-Host ""
Write-Host "Waiting for deployment to complete..." -ForegroundColor Yellow
kubectl rollout status deployment/plant-classifier -n $Namespace --timeout=5m

Write-Host ""
Write-Host "✅ Deployment successful!" -ForegroundColor Green
Write-Host ""

Write-Host "Deployed resources:" -ForegroundColor Cyan
Write-Host ""
Write-Host "Pods:" -ForegroundColor Yellow
kubectl get pods -n $Namespace -l app=plant-classifier

Write-Host ""
Write-Host "Services:" -ForegroundColor Yellow
kubectl get services -n $Namespace

Write-Host ""
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Access the API:" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "NodePort: http://localhost:30800" -ForegroundColor Green
Write-Host "Health Check: http://localhost:30800/health" -ForegroundColor Green
Write-Host "API Docs: http://localhost:30800/docs" -ForegroundColor Green
Write-Host ""
