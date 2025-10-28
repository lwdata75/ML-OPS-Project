#!/usr/bin/env pwsh
# Test Airflow Retraining Pipeline

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Testing Airflow Pipeline" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check if Airflow is running
Write-Host "1. Checking Airflow status..." -ForegroundColor Yellow
$airflowRunning = docker ps --filter "name=airflow-webserver" --filter "health=healthy" --format "{{.Names}}"
if (-not $airflowRunning) {
    Write-Host "   [ERROR] Airflow is not running!" -ForegroundColor Red
    Write-Host "   Please run: scripts\start-airflow.ps1" -ForegroundColor Yellow
    exit 1
}
Write-Host "   [OK] Airflow is running" -ForegroundColor Green

# Step 2: Check if DAG exists
Write-Host ""
Write-Host "2. Checking DAG..." -ForegroundColor Yellow
$dagCheck = docker exec mlproject-airflow-webserver-1 airflow dags list 2>&1 | Select-String "plant_classification_retraining"
if ($dagCheck) {
    Write-Host "   [OK] DAG found: plant_classification_retraining" -ForegroundColor Green
} else {
    Write-Host "   [ERROR] DAG not found!" -ForegroundColor Red
    exit 1
}

# Step 3: Unpause the DAG
Write-Host ""
Write-Host "3. Enabling the DAG..." -ForegroundColor Yellow
docker exec mlproject-airflow-webserver-1 airflow dags unpause plant_classification_retraining | Out-Null
Write-Host "   [OK] DAG is now enabled" -ForegroundColor Green

# Step 4: Create test data flag
Write-Host ""
Write-Host "4. Creating test data flag..." -ForegroundColor Yellow
$flagPath = "data\.new_data_available"
if (-not (Test-Path $flagPath)) {
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "New data available for retraining - Test run at $timestamp" | Out-File -FilePath $flagPath -Encoding UTF8
    Write-Host "   [OK] Created: $flagPath" -ForegroundColor Green
} else {
    Write-Host "   [OK] Flag already exists: $flagPath" -ForegroundColor Green
}

# Step 5: Copy some test images to simulate new data
Write-Host ""
Write-Host "5. Preparing test images..." -ForegroundColor Yellow
$testDirs = @("data/raw/dandelion", "data/raw/grass")
$testSourceDirs = @("data/test_images/dandelion", "data/test_images/grass")

for ($i = 0; $i -lt $testDirs.Length; $i++) {
    $targetDir = $testDirs[$i]
    $sourceDir = $testSourceDirs[$i]
    
    if (-not (Test-Path $targetDir)) {
        New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
    }
    
    if (Test-Path $sourceDir) {
        $files = Get-ChildItem -Path $sourceDir -Filter "*.jpg" | Select-Object -First 5
        foreach ($file in $files) {
            $destPath = Join-Path $targetDir $file.Name
            if (-not (Test-Path $destPath)) {
                Copy-Item $file.FullName -Destination $destPath -Force
            }
        }
        Write-Host "   [OK] Added test images to: $targetDir" -ForegroundColor Green
    }
}

# Step 6: Trigger the DAG
Write-Host ""
Write-Host "6. Triggering DAG run..." -ForegroundColor Yellow
$runId = "test_run_" + (Get-Date -Format "yyyyMMdd_HHmmss")
docker exec mlproject-airflow-webserver-1 airflow dags trigger plant_classification_retraining --run-id $runId | Out-Null
Write-Host "   [OK] DAG triggered with run_id: $runId" -ForegroundColor Green

# Step 7: Show how to monitor
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Test Pipeline Triggered!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Monitor the pipeline:" -ForegroundColor Yellow
Write-Host "  1. Open: http://localhost:8080" -ForegroundColor White
Write-Host "  2. Login: airflow / airflow" -ForegroundColor White
Write-Host "  3. Click on 'plant_classification_retraining' DAG" -ForegroundColor White
Write-Host "  4. Watch the tasks execute in Graph view" -ForegroundColor White
Write-Host ""
Write-Host "Check task logs:" -ForegroundColor Yellow
Write-Host "  docker exec mlproject-airflow-webserver-1 airflow tasks logs plant_classification_retraining check_new_data $runId" -ForegroundColor White
Write-Host ""
Write-Host "View scheduler logs:" -ForegroundColor Yellow
Write-Host "  docker-compose -f docker-compose.airflow.yml logs -f airflow-scheduler" -ForegroundColor White
Write-Host ""
Write-Host "Expected flow:" -ForegroundColor Yellow
Write-Host "  [RUN] check_new_data (should find the flag)" -ForegroundColor White
Write-Host "  [RUN] download_new_data (processes images)" -ForegroundColor White
Write-Host "  [RUN] validate_data (checks quality)" -ForegroundColor White
Write-Host "  [RUN] preprocess_data (prepares images)" -ForegroundColor White
Write-Host "  [RUN] train_model (trains with MLflow)" -ForegroundColor White
Write-Host "  [RUN] evaluate_model (compares metrics)" -ForegroundColor White
Write-Host "  [MAYBE] register_model (if improvement > 1%)" -ForegroundColor White
Write-Host "  [SKIP] Most remaining tasks (deployment requires improvement)" -ForegroundColor Gray
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
