# Test Docker container locally

param(
    [string]$Port = "8000"
)

$ErrorActionPreference = "Stop"

$ImageName = "plant-classifier-api:latest"
$ContainerName = "plant-classifier-test"

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Testing Docker Container" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

# Stop and remove existing container if running
Write-Host "Cleaning up existing container..." -ForegroundColor Yellow
docker stop $ContainerName 2>$null
docker rm $ContainerName 2>$null

# Run the container
Write-Host "Starting container..." -ForegroundColor Yellow
docker run -d --name $ContainerName -p ${Port}:8000 $ImageName

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to start container!" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Container started!" -ForegroundColor Green
Write-Host ""

# Wait for container to be ready
Write-Host "Waiting for API to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Test health endpoint
Write-Host "Testing health endpoint..." -ForegroundColor Yellow
$maxAttempts = 10
$attempt = 0
$success = $false

while ($attempt -lt $maxAttempts -and -not $success) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:${Port}/health" -Method GET -TimeoutSec 2
        if ($response.StatusCode -eq 200) {
            $success = $true
            Write-Host "✅ Health check passed!" -ForegroundColor Green
            Write-Host ""
            Write-Host "Response:" -ForegroundColor Cyan
            $response.Content | ConvertFrom-Json | ConvertTo-Json -Depth 3
        }
    } catch {
        $attempt++
        Write-Host "Attempt $attempt/$maxAttempts..." -ForegroundColor Yellow
        Start-Sleep -Seconds 2
    }
}

if (-not $success) {
    Write-Host "❌ Health check failed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Container logs:" -ForegroundColor Yellow
    docker logs $ContainerName
    exit 1
}

Write-Host ""
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Container is running!" -ForegroundColor Green
Write-Host "==================================" -ForegroundColor Cyan
Write-Host "API URL: http://localhost:${Port}" -ForegroundColor Green
Write-Host "Health: http://localhost:${Port}/health" -ForegroundColor Green
Write-Host "Docs: http://localhost:${Port}/docs" -ForegroundColor Green
Write-Host ""
Write-Host "To view logs:" -ForegroundColor Yellow
Write-Host "  docker logs -f $ContainerName" -ForegroundColor White
Write-Host ""
Write-Host "To stop:" -ForegroundColor Yellow
Write-Host "  docker stop $ContainerName" -ForegroundColor White
Write-Host ""
