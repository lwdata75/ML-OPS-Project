# Cleanup Kubernetes deployment

param(
    [string]$Namespace = "mlops"
)

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Cleaning up Kubernetes deployment" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Deleting services..." -ForegroundColor Yellow
kubectl delete -f k8s/service.yaml --ignore-not-found=true

Write-Host ""
Write-Host "Deleting deployment..." -ForegroundColor Yellow
kubectl delete -f k8s/deployment.yaml --ignore-not-found=true

Write-Host ""
Write-Host "Deleting configmap..." -ForegroundColor Yellow
kubectl delete -f k8s/configmap.yaml --ignore-not-found=true

Write-Host ""
Write-Host "✅ Cleanup complete!" -ForegroundColor Green
Write-Host ""

Write-Host "Remaining resources in namespace $Namespace:" -ForegroundColor Cyan
kubectl get all -n $Namespace
