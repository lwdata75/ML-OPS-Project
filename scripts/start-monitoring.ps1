#!/usr/bin/env pwsh
# Start Monitoring Stack (Prometheus + Grafana)

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Starting Monitoring Stack" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check if Docker is running
Write-Host "1. Checking Docker..." -ForegroundColor Yellow
$dockerRunning = docker ps 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "   [ERROR] Docker is not running!" -ForegroundColor Red
    Write-Host "   Please start Docker Desktop first" -ForegroundColor Yellow
    exit 1
}
Write-Host "   [OK] Docker is running" -ForegroundColor Green

# Step 2: Create necessary directories
Write-Host ""
Write-Host "2. Creating directories..." -ForegroundColor Yellow
$dirs = @(
    "docker/prometheus/rules",
    "docker/grafana/provisioning/datasources",
    "docker/grafana/provisioning/dashboards",
    "docker/grafana/dashboards"
)
foreach ($dir in $dirs) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "   Created: $dir" -ForegroundColor Green
    } else {
        Write-Host "   Exists: $dir" -ForegroundColor Gray
    }
}

# Step 3: Start monitoring services
Write-Host ""
Write-Host "3. Starting monitoring services..." -ForegroundColor Yellow
Write-Host "   This may take a minute..." -ForegroundColor Gray

docker-compose -f docker-compose.monitoring.yml up -d

if ($LASTEXITCODE -ne 0) {
    Write-Host "   [ERROR] Failed to start monitoring services" -ForegroundColor Red
    exit 1
}

# Step 4: Wait for services to be healthy
Write-Host ""
Write-Host "4. Waiting for services to be ready..." -ForegroundColor Yellow
$maxWait = 60
$waited = 0
$interval = 5

while ($waited -lt $maxWait) {
    Start-Sleep -Seconds $interval
    $waited += $interval
    
    $prometheusHealthy = docker ps --filter "name=prometheus" --filter "health=healthy" --format "{{.Names}}"
    $grafanaHealthy = docker ps --filter "name=grafana" --format "{{.Names}}"
    
    if ($prometheusHealthy -or $grafanaHealthy) {
        Write-Host "   [OK] Services are starting up!" -ForegroundColor Green
        break
    }
    
    Write-Host "   [WAIT] Waiting... ($waited/$maxWait seconds)" -ForegroundColor Gray
}

# Step 5: Check service status
Write-Host ""
Write-Host "5. Checking service status..." -ForegroundColor Yellow
docker-compose -f docker-compose.monitoring.yml ps

# Step 6: Show access information
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Monitoring Stack is Ready!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Access URLs:" -ForegroundColor Yellow
Write-Host "  Grafana:        http://localhost:3000" -ForegroundColor White
Write-Host "    Username:     admin" -ForegroundColor White
Write-Host "    Password:     admin" -ForegroundColor White
Write-Host ""
Write-Host "  Prometheus:     http://localhost:9090" -ForegroundColor White
Write-Host "  Node Exporter:  http://localhost:9100/metrics" -ForegroundColor White
Write-Host "  cAdvisor:       http://localhost:8082" -ForegroundColor White
Write-Host "  Pushgateway:    http://localhost:9091" -ForegroundColor White
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Open Grafana at http://localhost:3000" -ForegroundColor White
Write-Host "  2. Login with admin/admin" -ForegroundColor White
Write-Host "  3. Navigate to Dashboards to view metrics" -ForegroundColor White
Write-Host "  4. Check Prometheus targets at http://localhost:9090/targets" -ForegroundColor White
Write-Host ""
Write-Host "View logs:" -ForegroundColor Yellow
Write-Host "  docker-compose -f docker-compose.monitoring.yml logs -f" -ForegroundColor White
Write-Host ""
Write-Host "Stop monitoring:" -ForegroundColor Yellow
Write-Host "  docker-compose -f docker-compose.monitoring.yml down" -ForegroundColor White
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
