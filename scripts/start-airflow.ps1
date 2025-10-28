#!/usr/bin/env pwsh
# Setup and Start Apache Airflow

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Apache Airflow Setup" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Create necessary directories
Write-Host "1. Creating Airflow directories..." -ForegroundColor Yellow
$dirs = @("airflow/logs", "airflow/plugins")
foreach ($dir in $dirs) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "   Created: $dir" -ForegroundColor Green
    } else {
        Write-Host "   Exists: $dir" -ForegroundColor Gray
    }
}

# Step 2: Set Airflow UID (for Linux/Mac compatibility)
Write-Host ""
Write-Host "2. Setting Airflow UID..." -ForegroundColor Yellow
$envContent = "AIRFLOW_UID=50000`n_AIRFLOW_WWW_USER_USERNAME=airflow`n_AIRFLOW_WWW_USER_PASSWORD=airflow"
$envContent | Out-File -FilePath ".env" -Encoding UTF8
Write-Host "   Created .env file" -ForegroundColor Green

# Step 3: Check if other services are running
Write-Host ""
Write-Host "3. Checking dependencies..." -ForegroundColor Yellow

$mlflowRunning = docker ps --filter "name=mlflow-server" --filter "status=running" --format "{{.Names}}"
if ($mlflowRunning) {
    Write-Host "   [OK] MLflow is running" -ForegroundColor Green
} else {
    Write-Host "   [WARN] MLflow is not running - starting it..." -ForegroundColor Yellow
    docker-compose -f docker-compose.mlflow.yml up -d
    Start-Sleep -Seconds 10
}

$minioRunning = docker ps --filter "name=minio" --filter "status=running" --format "{{.Names}}"
if ($minioRunning) {
    Write-Host "   [OK] MinIO is running" -ForegroundColor Green
} else {
    Write-Host "   [WARN] MinIO is not running - starting it..." -ForegroundColor Yellow
    docker-compose -f docker-compose.mlflow.yml up -d
    Start-Sleep -Seconds 10
}

# Step 4: Start Airflow
Write-Host ""
Write-Host "4. Starting Airflow services..." -ForegroundColor Yellow
Write-Host "   This may take 1-2 minutes on first run..." -ForegroundColor Gray

docker-compose -f docker-compose.airflow.yml up -d

# Step 5: Wait for initialization
Write-Host ""
Write-Host "5. Waiting for Airflow initialization..." -ForegroundColor Yellow
$maxWait = 120  # 2 minutes
$waited = 0
$interval = 5

while ($waited -lt $maxWait) {
    Start-Sleep -Seconds $interval
    $waited += $interval
    
    $webserverHealthy = docker ps --filter "name=airflow-webserver" --filter "health=healthy" --format "{{.Names}}"
    if ($webserverHealthy) {
        Write-Host "   [OK] Airflow webserver is healthy!" -ForegroundColor Green
        break
    }
    
    Write-Host "   [WAIT] Waiting... ($waited/$maxWait seconds)" -ForegroundColor Gray
}

# Step 6: Check status
Write-Host ""
Write-Host "6. Checking services status..." -ForegroundColor Yellow
docker-compose -f docker-compose.airflow.yml ps

# Step 7: Show access information
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Airflow is Ready!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Access Information:" -ForegroundColor Yellow
Write-Host "  Airflow UI:    http://localhost:8080" -ForegroundColor White
Write-Host "  Username:      airflow" -ForegroundColor White
Write-Host "  Password:      airflow" -ForegroundColor White
Write-Host ""
Write-Host "  MLflow UI:     http://localhost:5000" -ForegroundColor White
Write-Host "  MinIO Console: http://localhost:9001" -ForegroundColor White
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Open http://localhost:8080 in your browser" -ForegroundColor White
Write-Host "  2. Login with airflow/airflow" -ForegroundColor White
Write-Host "  3. Find plant_classification_retraining DAG" -ForegroundColor White
Write-Host "  4. Toggle it ON to enable" -ForegroundColor White
Write-Host "  5. Click Play button to trigger manually" -ForegroundColor White
Write-Host ""
Write-Host "View logs:" -ForegroundColor Yellow
Write-Host "  docker-compose -f docker-compose.airflow.yml logs -f" -ForegroundColor White
Write-Host ""
Write-Host "Stop Airflow:" -ForegroundColor Yellow
Write-Host "  docker-compose -f docker-compose.airflow.yml down" -ForegroundColor White
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
