# Build Docker image locally (PowerShell version)

param(
    [string]$Tag = "latest"
)

$ErrorActionPreference = "Stop"

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Building Docker Image" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

$ImageName = "plant-classifier-api"
$ImageTag = $Tag

Write-Host "Image: ${ImageName}:${ImageTag}" -ForegroundColor Yellow
Write-Host ""

# Build the image
Write-Host "Building image..." -ForegroundColor Green
docker build -t "${ImageName}:${ImageTag}" .

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Image built successfully!" -ForegroundColor Green
    Write-Host ""
    
    Write-Host "Image details:" -ForegroundColor Cyan
    docker images | Select-String $ImageName
    
    Write-Host ""
    Write-Host "To test the image:" -ForegroundColor Yellow
    Write-Host "  docker run -p 8000:8000 ${ImageName}:${ImageTag}" -ForegroundColor White
} else {
    Write-Host "❌ Build failed!" -ForegroundColor Red
    exit 1
}
