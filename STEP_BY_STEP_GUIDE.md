# 📚 Step-by-Step Guide - MLOps Project

This guide provides **detailed instructions** for demonstrating and running each of the 10 MLOps objectives.

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Objective 1: Data Extraction & Preprocessing](#objective-1-data-extraction--preprocessing)
- [Objective 2: Model Training](#objective-2-model-training)
- [Objective 3: S3 Storage (MinIO)](#objective-3-s3-storage-minio)
- [Objective 4: MLflow Experiment Tracking](#objective-4-mlflow-experiment-tracking)
- [Objective 5: REST API with FastAPI](#objective-5-rest-api-with-fastapi)
- [Objective 6: Streamlit Web Application](#objective-6-streamlit-web-application)
- [Objective 7: Kubernetes Deployment](#objective-7-kubernetes-deployment)
- [Objective 8: GitHub Version Control](#objective-8-github-version-control)
- [Objective 9: Apache Airflow (BONUS)](#objective-9-apache-airflow-bonus)
- [Objective 10: Monitoring (BONUS)](#objective-10-monitoring-bonus)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before starting, ensure you have:

### Required Software
- ✅ **Python 3.9+** installed
- ✅ **Docker Desktop** installed and running
- ✅ **Kubernetes** enabled in Docker Desktop
- ✅ **Git** installed
- ✅ **PowerShell** or terminal access

### System Requirements
- **8GB+ RAM** (16GB recommended)
- **10GB+ free disk space**
- **Internet connection** for downloading images and Docker images

### Initial Setup

1. **Clone the repository** (if not already done)
```bash
git clone <your-repo-url>
cd "ML Project"
```

2. **Create and activate virtual environment**
```powershell
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate
```

3. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

4. **Verify Docker is running**
```powershell
docker --version
docker ps
```

---

## Objective 1: Data Extraction & Preprocessing

### ✅ What Was Implemented

A complete data pipeline that:
- Downloads plant images from URLs in CSV files
- Validates and cleans downloaded images
- Applies preprocessing (resize, normalize, validate)
- Creates train/validation/test splits (70%/15%/15%)
- Stores metadata for reproducibility
- Manages feature store for processed data

### 🚀 How to Run

#### Option 1: Run Complete Pipeline

```powershell
# Activate virtual environment
.\venv\Scripts\activate

# Run the data pipeline
python run_data_pipeline.py
```

#### Option 2: Use Individual Modules

```python
from src.data.extract import ImageExtractor
from src.data.preprocess import ImagePreprocessor
from src.data.database import DataSplitter

# Extract images
extractor = ImageExtractor(
    csv_file="dandelion.csv",
    output_dir="data/raw/dandelion"
)
extractor.download_images()

# Preprocess
preprocessor = ImagePreprocessor(
    input_dir="data/raw",
    output_dir="data/processed"
)
preprocessor.process_all()

# Create splits
splitter = DataSplitter(
    data_dir="data/processed",
    output_dir="data/splits"
)
splitter.create_splits()
```

### 🔍 How to Verify

1. **Check downloaded images**
```powershell
ls data/raw/dandelion/*.jpg
ls data/raw/grass/*.jpg
```

2. **Check processed images**
```powershell
ls data/processed/dandelion/*.jpg
ls data/processed/grass/*.jpg
```

3. **Verify splits**
```powershell
cat data/splits/metadata.json
ls data/splits/train.csv
ls data/splits/val.csv
ls data/splits/test.csv
```

### 📊 Expected Results

```
Data Pipeline Results:
✓ Downloaded: 900-1000 dandelion images
✓ Downloaded: 800-900 grass images
✓ Training split: ~70% of images
✓ Validation split: ~15% of images
✓ Test split: ~15% of images
✓ Metadata JSON created with split information
```

### 📁 Files Created

```
data/
├── raw/
│   ├── dandelion/
│   │   └── [downloaded images]
│   └── grass/
│       └── [downloaded images]
├── processed/
│   ├── dandelion/
│   │   └── [preprocessed images]
│   └── grass/
│       └── [preprocessed images]
└── splits/
    ├── train.csv
    ├── val.csv
    ├── test.csv
    └── metadata.json
```

---

## Objective 2: Model Training

### ✅ What Was Implemented

Deep learning model training with:
- **Architecture**: FastAI ResNet34 with transfer learning
- **Task**: Binary classification (Dandelion vs Grass)
- **Data Augmentation**: Rotation, flip, brightness, contrast
- **Training**: Fine-tuning with progressive learning rates
- **Evaluation**: Accuracy, loss, confusion matrix
- **Export**: Model saved as `.pkl` file with metadata

### 🚀 How to Run

#### Option 1: Basic Training (No MLflow)

```powershell
# Activate virtual environment
.\venv\Scripts\activate

# Run basic training
python run_training.py
```

#### Option 2: Training with MLflow (Recommended)

```powershell
# Start MLflow and MinIO services first
docker-compose -f docker-compose.mlflow.yml up -d

# Wait for services to start (30 seconds)
Start-Sleep -Seconds 30

# Run training with MLflow tracking
python run_training_with_mlflow.py
```

#### Option 3: Use Training Module Directly

```python
from src.models.train import PlantClassifierTrainer

# Initialize trainer
trainer = PlantClassifierTrainer(
    data_dir="data/processed",
    model_name="resnet34",
    batch_size=32,
    epochs=10
)

# Train model
learner = trainer.train()

# Export model
trainer.export_model(
    learner=learner,
    output_path="models/plant_classifier.pkl"
)
```

### 🔍 How to Verify

1. **Check training output**
   - Look for training progress in console
   - Verify accuracy metrics (should be >90%)

2. **Check saved model**
```powershell
ls models/plant_classifier_*.pkl
cat models/plant_classifier_*_metadata.json
```

3. **Test model inference**
```python
from fastai.vision.all import load_learner

# Load model
learner = load_learner("models/plant_classifier_final.pkl")

# Test prediction
prediction = learner.predict("data/test_images/dandelion/image.jpg")
print(f"Prediction: {prediction[0]}")
print(f"Confidence: {prediction[2].max():.2%}")
```

### 📊 Expected Results

```
Training Results:
✓ Final training accuracy: >95%
✓ Validation accuracy: >90%
✓ Model size: ~80-100 MB
✓ Training time: 5-15 minutes (depending on hardware)
✓ Model file: models/plant_classifier_final.pkl
✓ Metadata file: models/plant_classifier_final_metadata.json
```

### 📈 Training Metrics

| Metric | Expected Value |
|--------|---------------|
| Train Accuracy | >95% |
| Val Accuracy | >90% |
| Train Loss | <0.2 |
| Val Loss | <0.3 |
| Epochs | 10 |
| Batch Size | 32 |

---

## Objective 3: S3 Storage (MinIO)

### ✅ What Was Implemented

S3-compatible object storage using MinIO:
- **Storage**: MinIO as local S3-compatible service
- **Bucket Management**: Automatic bucket creation
- **Model Versioning**: Timestamp-based versioning
- **Metadata**: JSON metadata stored with models
- **Integration**: Connected with MLflow for artifact storage
- **API**: S3Storage class for programmatic access

### 🚀 How to Run

#### Step 1: Start MinIO Service

```powershell
# Start MinIO and required services
docker-compose -f docker-compose.mlflow.yml up -d

# Verify MinIO is running
docker ps | Select-String "minio"
```

#### Step 2: Upload Model to S3

```python
from src.storage.s3_storage import S3Storage

# Initialize S3 storage
storage = S3Storage(
    endpoint="localhost:9000",
    access_key="minioadmin",
    secret_key="minioadmin",
    bucket_name="mlflow"
)

# Create bucket if not exists
storage.create_bucket()

# Upload model
model_path = "models/plant_classifier_final.pkl"
s3_path = storage.upload_model(
    local_path=model_path,
    model_name="plant_classifier",
    version="v1.0"
)

print(f"Model uploaded to: {s3_path}")
```

#### Step 3: Download Model from S3

```python
# List available models
models = storage.list_models()
print(f"Available models: {models}")

# Download specific model
local_path = storage.download_model(
    s3_path="models/plant_classifier_v1.0.pkl",
    local_path="downloaded_model.pkl"
)

print(f"Model downloaded to: {local_path}")
```

### 🔍 How to Verify

1. **Access MinIO Console**
   - URL: http://localhost:9001
   - Username: `minioadmin`
   - Password: `minioadmin`

2. **Verify Bucket Created**
   - Look for `mlflow` bucket in MinIO console
   - Check for uploaded models in `models/` prefix

3. **Check Model Files**
```powershell
# Using MinIO client (mc)
docker run --rm -it --network host minio/mc alias set myminio http://localhost:9000 minioadmin minioadmin
docker run --rm -it --network host minio/mc ls myminio/mlflow/models/
```

### 📊 Expected Results

```
S3 Storage Results:
✓ MinIO service running on port 9000 (API) and 9001 (Console)
✓ Bucket 'mlflow' created
✓ Models uploaded with versioning
✓ Metadata stored alongside models
✓ Models downloadable programmatically
```

### 🗂️ S3 Structure

```
s3://mlflow/
├── models/
│   ├── plant_classifier_v1.0.pkl
│   ├── plant_classifier_v1.0_metadata.json
│   └── plant_classifier_v1.1.pkl
└── mlflow/
    └── [MLflow artifacts]
```

---

## Objective 4: MLflow Experiment Tracking

### ✅ What Was Implemented

Complete experiment tracking system:
- **MLflow Server**: Tracking server with PostgreSQL backend
- **Experiment Logging**: Parameters, metrics, artifacts
- **Model Registry**: Model versioning and staging
- **S3 Integration**: Artifact storage in MinIO
- **UI**: Web interface for experiment comparison
- **API**: Programmatic access to experiments

### 🚀 How to Run

#### Step 1: Start MLflow Services

```powershell
# Start MLflow, PostgreSQL, and MinIO
docker-compose -f docker-compose.mlflow.yml up -d

# Wait for services to initialize
Start-Sleep -Seconds 30

# Verify services are running
docker ps
```

#### Step 2: Run Training with MLflow

```powershell
# Run training with automatic MLflow logging
python run_training_with_mlflow.py
```

#### Step 3: Access MLflow UI

1. **Open browser**: http://localhost:5000
2. **View experiments**: See all logged runs
3. **Compare runs**: Select multiple runs to compare
4. **View artifacts**: Check stored models and plots

### 🔍 How to Verify

1. **Check MLflow UI**
   - URL: http://localhost:5000
   - Look for "plant_classification" experiment
   - Verify runs with metrics and parameters

2. **Query experiments programmatically**
```python
import mlflow

# Set tracking URI
mlflow.set_tracking_uri("http://localhost:5000")

# Get experiment
experiment = mlflow.get_experiment_by_name("plant_classification")
print(f"Experiment ID: {experiment.experiment_id}")

# List runs
runs = mlflow.search_runs(experiment_ids=[experiment.experiment_id])
print(f"Number of runs: {len(runs)}")
print(runs[['run_id', 'metrics.val_accuracy', 'params.learning_rate']])
```

3. **Check logged metrics**
```python
# Get specific run
run_id = "your_run_id_here"
run = mlflow.get_run(run_id)

# Print metrics
print(f"Validation Accuracy: {run.data.metrics['val_accuracy']}")
print(f"Training Loss: {run.data.metrics['train_loss']}")
```

### 📊 Expected Results

```
MLflow Tracking Results:
✓ MLflow UI accessible at http://localhost:5000
✓ Experiments logged with unique run IDs
✓ Metrics tracked: accuracy, loss, learning_rate
✓ Parameters logged: batch_size, epochs, model_name
✓ Artifacts stored: model files, training plots
✓ Model registry: Models registered with versions
```

### 📈 Logged Information

| Category | Items Logged |
|----------|-------------|
| **Parameters** | model_name, batch_size, epochs, learning_rate, image_size |
| **Metrics** | train_accuracy, val_accuracy, train_loss, val_loss |
| **Artifacts** | model.pkl, confusion_matrix.png, training_curve.png |
| **Tags** | model_type, framework, dataset |

---

## Objective 5: REST API with FastAPI

### ✅ What Was Implemented

Production-ready REST API:
- **Framework**: FastAPI with async support
- **Endpoints**: `/predict`, `/health`, `/info`, `/metrics`
- **Features**: 
  - Image upload and validation
  - Batch predictions
  - Health monitoring
  - Prometheus metrics
  - Error handling
  - CORS support
- **Documentation**: Auto-generated OpenAPI docs

### 🚀 How to Run

#### Option 1: Direct Python Execution

```powershell
# Activate virtual environment
.\venv\Scripts\activate

# Start API
python run_api.py
```

#### Option 2: Using Uvicorn Directly

```powershell
# Start with auto-reload for development
uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000
```

#### Option 3: Using Batch Script (Windows)

```powershell
# Use the provided batch file
.\start_api.bat
```

### 🔍 How to Verify

#### 1. Check API is Running

```powershell
# Health check
Invoke-WebRequest -Uri http://localhost:8000/health | Select-Object -ExpandProperty Content
```

Expected response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2025-10-28T10:30:00"
}
```

#### 2. Access API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

#### 3. Test Prediction Endpoint

**Using cURL:**
```powershell
curl -X POST "http://localhost:8000/predict" `
  -F "file=@data/test_images/dandelion/image.jpg"
```

**Using PowerShell:**
```powershell
$image = Get-Item "data/test_images/dandelion/test.jpg"
$form = @{
    file = $image
}
Invoke-RestMethod -Uri "http://localhost:8000/predict" -Method Post -Form $form
```

**Using Python:**
```python
import requests

url = "http://localhost:8000/predict"
files = {"file": open("data/test_images/dandelion/test.jpg", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

#### 4. Check Prometheus Metrics

```powershell
Invoke-WebRequest -Uri http://localhost:8000/metrics | Select-Object -ExpandProperty Content
```

### 📊 Expected Results

```json
{
  "prediction": "dandelion",
  "confidence": 0.9654,
  "probabilities": {
    "dandelion": 0.9654,
    "grass": 0.0346
  },
  "inference_time": 0.123
}
```

### 🎯 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root endpoint, returns API info |
| `/health` | GET | Health check |
| `/info` | GET | Model and API information |
| `/predict` | POST | Single image prediction |
| `/predict/batch` | POST | Batch predictions |
| `/metrics` | GET | Prometheus metrics |
| `/docs` | GET | Interactive API documentation |
| `/redoc` | GET | Alternative API documentation |

### 📈 Prometheus Metrics

The API exposes the following metrics:

- `api_requests_total`: Total number of API requests
- `api_request_duration_seconds`: Request duration histogram
- `model_inference_duration_seconds`: Model inference time
- `model_predictions_total`: Total predictions made
- `model_accuracy_gauge`: Current model accuracy
- `api_errors_total`: Total API errors

---

## Objective 6: Streamlit Web Application

### ✅ What Was Implemented

Interactive web UI with Streamlit:
- **Image Upload**: Drag-and-drop or file browser
- **Real-time Prediction**: Instant classification
- **Confidence Visualization**: Progress bars and charts
- **Example Images**: Pre-loaded test images
- **Model Info**: Display model metadata
- **Error Handling**: User-friendly error messages
- **Responsive Design**: Works on different screen sizes

### 🚀 How to Run

#### Option 1: Using Python

```powershell
# Activate virtual environment
.\venv\Scripts\activate

# Start Streamlit app
streamlit run streamlit_app.py
```

#### Option 2: Using Batch Script (Windows)

```powershell
# Use the provided batch file
.\start_webapp.bat
```

#### Option 3: With Custom Port

```powershell
streamlit run streamlit_app.py --server.port 8501
```

### 🔍 How to Verify

1. **Access Web Application**
   - URL: http://localhost:8501
   - Should see "Plant Classification" title
   - UI should load without errors

2. **Test Image Upload**
   - Click "Browse files" or drag an image
   - Upload a dandelion or grass image
   - Click "Classify Image"
   - See prediction result with confidence

3. **Test Example Images**
   - Use the "Try Example Images" section
   - Select a sample image
   - Verify prediction appears

4. **Check Model Information**
   - Expand "Model Information" section
   - Verify model details are displayed

### 📊 Expected Results

**UI Features:**
```
✓ Clean, professional interface
✓ Image upload working
✓ Predictions display correctly
✓ Confidence scores shown as percentages
✓ Example images loadable
✓ Model metadata displayed
✓ Responsive to window size
```

**Prediction Display:**
```
🌿 Prediction: Dandelion
Confidence: 96.54%

Probabilities:
├── Dandelion: ████████████ 96.54%
└── Grass:     ███ 3.46%

Inference Time: 0.12 seconds
```

### 🎨 Web App Features

| Feature | Description |
|---------|-------------|
| **File Upload** | Supports JPG, PNG, JPEG formats |
| **Drag & Drop** | Easy image upload |
| **Live Preview** | Shows uploaded image |
| **Prediction** | Real-time classification |
| **Confidence** | Visual confidence meters |
| **Examples** | Pre-loaded test images |
| **Model Info** | Displays model metadata |
| **Error Handling** | User-friendly error messages |

### 📱 Screenshots

The webapp includes:
- **Header**: Project title and description
- **Sidebar**: File uploader and options
- **Main Area**: Image display and results
- **Footer**: Model information and stats

---

## Objective 7: Kubernetes Deployment

### ✅ What Was Implemented

Complete Kubernetes deployment:
- **Namespace**: Isolated `plant-classification` namespace
- **ConfigMap**: Configuration management
- **Deployment**: 2 replica pods with resource limits
- **Service**: LoadBalancer for external access
- **Docker Image**: Multi-stage optimized build
- **CI/CD**: GitHub Actions workflow
- **Automation**: PowerShell deployment scripts

### 🚀 How to Run

#### Step 1: Enable Kubernetes in Docker Desktop

1. Open Docker Desktop
2. Go to Settings → Kubernetes
3. Check "Enable Kubernetes"
4. Click "Apply & Restart"
5. Wait for Kubernetes to start (green indicator)

#### Step 2: Build Docker Image

```powershell
# Option 1: Using script
.\scripts\build-docker.ps1

# Option 2: Manual build
docker build -t plant-api:latest -f Dockerfile.api .
```

#### Step 3: Deploy to Kubernetes

```powershell
# Option 1: Using deployment script
.\scripts\deploy-k8s.ps1

# Option 2: Manual deployment
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

### 🔍 How to Verify

#### 1. Check Namespace

```powershell
kubectl get namespaces | Select-String "plant-classification"
```

#### 2. Check Pods

```powershell
kubectl get pods -n plant-classification
```

Expected output:
```
NAME                        READY   STATUS    RESTARTS   AGE
plant-api-xxxxxxxxx-xxxxx   1/1     Running   0          2m
plant-api-xxxxxxxxx-xxxxx   1/1     Running   0          2m
```

#### 3. Check Service

```powershell
kubectl get service -n plant-classification
```

Expected output:
```
NAME                TYPE           CLUSTER-IP      EXTERNAL-IP   PORT(S)          AGE
plant-api-service   LoadBalancer   10.96.xxx.xxx   localhost     8000:30080/TCP   2m
```

#### 4. Check ConfigMap

```powershell
kubectl get configmap -n plant-classification
kubectl describe configmap plant-api-config -n plant-classification
```

#### 5. Test API Access

```powershell
# Wait for service to be ready
Start-Sleep -Seconds 10

# Test health endpoint
Invoke-WebRequest -Uri http://localhost:8000/health
```

#### 6. View Logs

```powershell
# Get pod name
$podName = kubectl get pods -n plant-classification -o jsonpath="{.items[0].metadata.name}"

# View logs
kubectl logs -n plant-classification $podName

# Follow logs
kubectl logs -n plant-classification $podName -f
```

### 📊 Expected Results

```
Kubernetes Deployment Results:
✓ Namespace: plant-classification created
✓ ConfigMap: plant-api-config created
✓ Deployment: plant-api with 2 replicas
✓ Service: LoadBalancer exposing port 8000
✓ Pods: 2/2 running
✓ API accessible at http://localhost:8000
```

### 🏗️ Kubernetes Resources

| Resource | Name | Details |
|----------|------|---------|
| **Namespace** | plant-classification | Isolated environment |
| **ConfigMap** | plant-api-config | Environment variables |
| **Deployment** | plant-api | 2 replicas, health checks |
| **Service** | plant-api-service | LoadBalancer, port 8000 |
| **Image** | plant-api:latest | Optimized Docker image |

### 🔧 Resource Configuration

```yaml
Resources per Pod:
- CPU Request: 100m
- CPU Limit: 500m
- Memory Request: 256Mi
- Memory Limit: 512Mi

Health Checks:
- Liveness Probe: /health (every 10s)
- Readiness Probe: /health (every 5s)
- Startup Probe: /health (max 30s)
```

### 🧹 Cleanup

```powershell
# Option 1: Using cleanup script
.\scripts\cleanup-k8s.ps1

# Option 2: Manual cleanup
kubectl delete namespace plant-classification
```

---

## Objective 8: GitHub Version Control

### ✅ What Was Implemented

Professional GitHub repository with:
- **Clean Structure**: Organized folders and files
- **Documentation**: Comprehensive README and guides
- **Git Workflows**: Branching, committing, PR process
- **Issue Templates**: Bug reports and feature requests
- **PR Templates**: Structured pull request format
- **CI/CD**: GitHub Actions for automated testing and deployment
- **.gitignore**: Proper exclusion of generated files
- **License**: MIT license included

### 🚀 How to Set Up

#### Step 1: Initialize Git (if not already done)

```bash
# Navigate to project
cd "ML Project"

# Initialize git (if needed)
git init

# Check status
git status
```

#### Step 2: Configure Git

```bash
# Set user name and email
git config user.name "Your Name"
git config user.email "your.email@example.com"

# View configuration
git config --list
```

#### Step 3: Add Remote Repository

```bash
# Add remote (replace with your GitHub URL)
git remote add origin https://github.com/yourusername/plant-classification-mlops.git

# Verify remote
git remote -v
```

#### Step 4: Commit and Push

```bash
# Add all files
git add .

# Commit
git commit -m "Initial commit: Complete MLOps pipeline with all 10 objectives"

# Push to GitHub
git push -u origin main
```

### 🔍 How to Verify

1. **Check Git Status**
```bash
git status
git log --oneline
```

2. **Verify GitHub Repository**
   - Navigate to your GitHub repository URL
   - Check all files are present
   - Verify README displays correctly
   - Test issue templates
   - Check CI/CD workflows

3. **Test CI/CD Pipeline**
```bash
# Make a change
echo "# Test" >> test.txt

# Commit and push
git add test.txt
git commit -m "Test CI/CD"
git push

# Check GitHub Actions tab for workflow run
```

### 📊 Expected Results

```
GitHub Repository Structure:
✓ All source code committed
✓ README.md with badges and documentation
✓ STEP_BY_STEP_GUIDE.md (this file)
✓ CONTRIBUTING.md, CHANGELOG.md, LICENSE
✓ .gitignore properly excludes generated files
✓ Issue templates available
✓ PR template configured
✓ GitHub Actions workflow functional
✓ Repository organized and clean
```

### 📁 Git Workflow

| Stage | Command | Purpose |
|-------|---------|---------|
| **Check Status** | `git status` | See changed files |
| **Stage Changes** | `git add .` | Stage all changes |
| **Commit** | `git commit -m "message"` | Create commit |
| **Push** | `git push` | Upload to GitHub |
| **Pull** | `git pull` | Download changes |
| **Branch** | `git checkout -b feature` | Create branch |
| **Merge** | `git merge feature` | Merge branch |

### 🌿 Branching Strategy

```
main (production)
  │
  ├── develop (development)
  │    │
  │    ├── feature/data-pipeline
  │    ├── feature/model-training
  │    └── feature/api-development
  │
  └── hotfix/critical-bug
```

### 📝 Commit Message Guidelines

```bash
# Format
<type>(<scope>): <subject>

# Types
feat: New feature
fix: Bug fix
docs: Documentation
style: Formatting
refactor: Code restructuring
test: Adding tests
chore: Maintenance

# Examples
feat(api): Add batch prediction endpoint
fix(model): Resolve image preprocessing bug
docs(readme): Update installation instructions
```

---

## Objective 9: Apache Airflow (BONUS)

### ✅ What Was Implemented

Automated retraining pipeline with Apache Airflow:
- **13-Task DAG**: Complete end-to-end retraining workflow
- **Schedule**: Daily execution at 2:00 AM
- **Tasks**:
  1. Check for new data
  2. Validate data quality
  3. Preprocess new data
  4. Update data splits
  5. Train new model
  6. Evaluate model performance
  7. Compare with production model
  8. Register model in MLflow
  9. Upload to S3
  10. Update deployment config
  11. Deploy new model
  12. Run smoke tests
  13. Send notification
- **Monitoring**: Task status, logs, and metrics
- **Error Handling**: Retries and failure notifications

### 🚀 How to Run

#### Step 1: Start Airflow Services

```powershell
# Option 1: Using script
.\scripts\start-airflow.ps1

# Option 2: Using docker-compose
docker-compose -f docker-compose.airflow.yml up -d
```

Wait for services to start (1-2 minutes).

#### Step 2: Access Airflow UI

1. **Open browser**: http://localhost:8080
2. **Login credentials**:
   - Username: `admin`
   - Password: `admin`

#### Step 3: Trigger DAG

**Via UI:**
1. Find `plant_classification_retraining` DAG
2. Toggle to enable the DAG
3. Click "Trigger DAG" button (play icon)

**Via CLI:**
```powershell
# Get webserver container name
docker ps | Select-String "airflow-webserver"

# Trigger DAG
docker exec mlproject-airflow-webserver-1 airflow dags trigger plant_classification_retraining
```

**Via Script (for testing):**
```powershell
.\scripts\test-airflow-pipeline.ps1
```

### 🔍 How to Verify

#### 1. Check Airflow Services

```powershell
docker ps --format "table {{.Names}}\t{{.Status}}" | Select-String "airflow"
```

Expected services:
```
mlproject-airflow-webserver-1   Up
mlproject-airflow-scheduler-1   Up
mlproject-airflow-worker-1      Up
mlproject-postgres-airflow-1    Up
mlproject-redis-1              Up
```

#### 2. View DAG in UI

- Navigate to http://localhost:8080/dags
- Look for `plant_classification_retraining`
- Status should be "running" or "success"

#### 3. Monitor DAG Run

- Click on the DAG name
- View Graph: See task dependencies
- View Grid: See execution timeline
- View Logs: Check task outputs

#### 4. Check Task Logs

```powershell
# Check specific task log
docker exec mlproject-airflow-webserver-1 airflow tasks logs plant_classification_retraining check_new_data 2025-10-28
```

#### 5. Verify DAG Success

```powershell
# List recent DAG runs
docker exec mlproject-airflow-webserver-1 airflow dags list-runs -d plant_classification_retraining
```

### 📊 Expected Results

```
Airflow Pipeline Results:
✓ Airflow UI accessible at http://localhost:8080
✓ DAG visible in DAGs list
✓ DAG run triggered successfully
✓ All 13 tasks execute in order
✓ Task logs available for debugging
✓ Execution time: 10-20 minutes
✓ Success notification (if configured)
✓ New model deployed automatically
```

### 🔄 DAG Task Flow

```
check_new_data
    ↓
validate_data
    ↓
preprocess_data
    ↓
update_splits
    ↓
train_model
    ↓
evaluate_model
    ↓
compare_models
    ↓
register_model
    ↓
upload_to_s3
    ↓
update_config
    ↓
deploy_model
    ↓
smoke_test
    ↓
send_notification
```

### 📋 Task Details

| Task | Duration | Description |
|------|----------|-------------|
| check_new_data | 5s | Check for new data flag |
| validate_data | 30s | Validate data quality |
| preprocess_data | 2min | Process new images |
| update_splits | 30s | Update train/val/test splits |
| train_model | 5-10min | Train new model |
| evaluate_model | 1min | Calculate metrics |
| compare_models | 10s | Compare with production |
| register_model | 15s | Register in MLflow |
| upload_to_s3 | 30s | Upload to MinIO |
| update_config | 5s | Update deployment config |
| deploy_model | 30s | Deploy to K8s |
| smoke_test | 30s | Test new deployment |
| send_notification | 5s | Send status notification |

### 🔧 Airflow Configuration

```python
# DAG Configuration
schedule_interval = "0 2 * * *"  # Daily at 2 AM
max_active_runs = 1
catchup = False
default_args = {
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'email_on_failure': True,
    'email_on_retry': False
}
```

### 🧹 Cleanup

```powershell
# Stop Airflow services
docker-compose -f docker-compose.airflow.yml down

# Remove volumes (caution: deletes data)
docker-compose -f docker-compose.airflow.yml down -v
```

---

## Objective 10: Monitoring (BONUS)

### ✅ What Was Implemented

Comprehensive monitoring with Prometheus and Grafana:
- **Prometheus**: Metrics collection and storage
  - 10 scrape targets configured
  - 15+ alert rules
  - 30-day retention
- **Grafana**: Visualization and dashboards
  - MLOps Overview dashboard
  - System metrics dashboard
  - Custom dashboards
- **Exporters**:
  - Node Exporter: System metrics (CPU, memory, disk)
  - cAdvisor: Container metrics
  - Pushgateway: Batch job metrics
- **API Metrics**: Custom instrumentation
  - Request rate and latency
  - Model inference time
  - Prediction counts
  - Error rates

### 🚀 How to Run

#### Step 1: Start Monitoring Stack

```powershell
# Option 1: Using script
.\scripts\start-monitoring.ps1

# Option 2: Using docker-compose
docker-compose -f docker-compose.monitoring.yml up -d
```

Wait for services to start (30 seconds).

#### Step 2: Start API (for full metrics)

```powershell
# Start API to generate application metrics
python run_api.py
```

#### Step 3: Access Dashboards

**Grafana:**
1. URL: http://localhost:3000
2. Login: `admin` / `admin`
3. Navigate to Dashboards

**Prometheus:**
1. URL: http://localhost:9090
2. Navigate to Targets or Graph

### 🔍 How to Verify

#### 1. Check Monitoring Services

```powershell
docker ps --format "table {{.Names}}\t{{.Status}}" | Select-String "prometheus|grafana|node-exporter|cadvisor"
```

Expected services:
```
mlproject-prometheus-1      Up
mlproject-grafana-1         Up
mlproject-node-exporter-1   Up
mlproject-cadvisor-1        Up
mlproject-pushgateway-1     Up
```

#### 2. Verify Prometheus Targets

```powershell
# Check target status
Invoke-WebRequest -Uri "http://localhost:9090/api/v1/targets" | 
  Select-Object -ExpandProperty Content | 
  ConvertFrom-Json
```

Or visit: http://localhost:9090/targets

Expected targets UP:
- prometheus (self)
- node-exporter
- cadvisor
- pushgateway
- plant-api (if running)

#### 3. Query Prometheus Metrics

```powershell
# Check CPU metrics
Invoke-WebRequest -Uri "http://localhost:9090/api/v1/query?query=node_cpu_seconds_total" |
  Select-Object -ExpandProperty Content |
  ConvertFrom-Json |
  Select-Object -ExpandProperty data |
  Select-Object -ExpandProperty result |
  Measure-Object |
  Select-Object Count
```

#### 4. Access Grafana Dashboards

1. Login to Grafana (http://localhost:3000)
2. Go to Dashboards → Browse
3. You should see:
   - MLOps Overview
   - Node Exporter Full (imported)
4. Open a dashboard
5. Verify data is flowing

#### 5. Test API Metrics

```powershell
# Make API requests to generate metrics
Invoke-WebRequest -Uri "http://localhost:8000/health"
Invoke-WebRequest -Uri "http://localhost:8000/info"

# Check API metrics endpoint
Invoke-WebRequest -Uri "http://localhost:8000/metrics" |
  Select-Object -ExpandProperty Content |
  Select-Object -First 20
```

### 📊 Expected Results

```
Monitoring Results:
✓ Prometheus accessible at http://localhost:9090
✓ Grafana accessible at http://localhost:3000
✓ 4-5 targets showing UP status
✓ System metrics flowing (CPU, memory, disk)
✓ Container metrics available
✓ API metrics (if API running)
✓ Dashboards displaying data
✓ Alerts configured (view in Prometheus)
```

### 📈 Available Metrics

#### System Metrics (Node Exporter)
```
node_cpu_seconds_total       # CPU usage by core
node_memory_MemTotal_bytes   # Total memory
node_memory_MemAvailable_bytes # Available memory
node_disk_read_bytes_total   # Disk read
node_disk_written_bytes_total # Disk write
node_network_receive_bytes_total # Network in
node_network_transmit_bytes_total # Network out
```

#### Container Metrics (cAdvisor)
```
container_cpu_usage_seconds_total # CPU per container
container_memory_usage_bytes      # Memory per container
container_network_receive_bytes_total # Network in
container_network_transmit_bytes_total # Network out
```

#### API Metrics (Custom)
```
api_requests_total               # Total API requests
api_request_duration_seconds     # Request latency
model_inference_duration_seconds # Model inference time
model_predictions_total          # Predictions count
model_accuracy_gauge            # Current accuracy
api_errors_total                # API errors
```

### 🎨 Grafana Dashboards

#### 1. Import Node Exporter Dashboard

1. In Grafana, click "+ " → Import
2. Enter dashboard ID: `1860`
3. Select Prometheus datasource
4. Click Import
5. Adjust time range to "Last 5 minutes"

#### 2. Create Custom Dashboard

```
Panels to add:
- API Request Rate (rate(api_requests_total[5m]))
- API Latency (histogram_quantile(0.95, api_request_duration_seconds))
- Model Inference Time (model_inference_duration_seconds)
- CPU Usage (node_cpu_seconds_total)
- Memory Usage (node_memory_MemAvailable_bytes)
- Container Count (count(container_cpu_usage_seconds_total))
```

### 🚨 Alert Rules

Configured alerts (view in Prometheus → Alerts):

| Alert | Condition | Severity |
|-------|-----------|----------|
| ModelAccuracyDegraded | accuracy < 85% | Warning |
| APIHighErrorRate | error_rate > 5% | Critical |
| APIDown | up == 0 for 1m | Critical |
| HighCPUUsage | cpu > 80% | Warning |
| HighMemoryUsage | memory > 85% | Warning |
| LowDiskSpace | disk < 15% | Critical |
| AirflowSchedulerDown | up == 0 for 2m | Critical |

### 🔍 Troubleshooting Monitoring

#### Dashboard Shows "No Data"

1. **Check time range**: Set to "Last 5 minutes"
2. **Verify Prometheus**:
```powershell
Invoke-WebRequest -Uri "http://localhost:9090/api/v1/query?query=up"
```
3. **Check datasource**: Configuration → Data Sources → Prometheus → Test

#### Target is DOWN

```powershell
# Check if service is running
docker ps | Select-String "<service-name>"

# Check Prometheus logs
docker logs mlproject-prometheus-1

# Verify service port
netstat -an | Select-String "<port>"
```

#### Metrics Not Appearing

```powershell
# Check if metrics endpoint works
Invoke-WebRequest -Uri "http://localhost:9100/metrics"  # Node Exporter
Invoke-WebRequest -Uri "http://localhost:8000/metrics"  # API

# Verify Prometheus scrape config
docker exec mlproject-prometheus-1 cat /etc/prometheus/prometheus.yml
```

### 📚 Monitoring Documentation

For more details, see:
- **[MONITORING_GUIDE.md](MONITORING_GUIDE.md)**: Complete monitoring guide
- **[MONITORING_IMPLEMENTATION.md](MONITORING_IMPLEMENTATION.md)**: Implementation details

### 🧹 Cleanup

```powershell
# Stop monitoring stack
docker-compose -f docker-compose.monitoring.yml down

# Remove volumes (optional)
docker-compose -f docker-compose.monitoring.yml down -v
```

---

## Troubleshooting

### General Issues

#### Docker Not Running

```powershell
# Start Docker Desktop
# Then verify:
docker --version
docker ps
```

#### Port Already in Use

```powershell
# Find process using port
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <PID> /F
```

#### Virtual Environment Issues

```powershell
# Recreate virtual environment
Remove-Item -Recurse -Force venv
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### Data Pipeline Issues

#### Download Failures

```
Problem: Images fail to download
Solution:
- Check internet connection
- Verify CSV URLs are valid
- Increase timeout in extract.py
```

#### Preprocessing Errors

```
Problem: Image preprocessing fails
Solution:
- Check image file integrity
- Verify PIL/Pillow is installed
- Check disk space
```

### Model Training Issues

#### CUDA Out of Memory

```
Problem: CUDA OOM during training
Solution:
- Reduce batch_size in config.yaml
- Use smaller image_size
- Train on CPU (set device='cpu')
```

#### Training Stalls

```
Problem: Training doesn't progress
Solution:
- Check data pipeline completed
- Verify data splits exist
- Check GPU/CPU availability
```

### API Issues

#### Model Not Loading

```
Problem: API fails to load model
Solution:
- Verify model file exists in models/
- Check model file format (.pkl)
- Ensure fastai version matches
```

#### Slow Predictions

```
Problem: API predictions are slow
Solution:
- Use GPU if available
- Reduce image preprocessing
- Optimize model loading
```

### Kubernetes Issues

#### Pods Not Starting

```powershell
# Check pod status
kubectl get pods -n plant-classification

# View pod logs
kubectl logs -n plant-classification <pod-name>

# Describe pod for events
kubectl describe pod -n plant-classification <pod-name>
```

#### Service Not Accessible

```powershell
# Check service
kubectl get svc -n plant-classification

# Port forward as workaround
kubectl port-forward -n plant-classification svc/plant-api-service 8000:8000
```

### Airflow Issues

#### DAG Not Appearing

```
Problem: DAG not visible in UI
Solution:
- Check DAG file syntax
- Verify file is in dags/ folder
- Check Airflow logs for parsing errors
- Refresh DAG list in UI
```

#### Tasks Failing

```powershell
# View task logs
docker exec mlproject-airflow-webserver-1 airflow tasks logs <dag_id> <task_id> <execution_date>

# Check Airflow scheduler logs
docker logs mlproject-airflow-scheduler-1
```

### Monitoring Issues

#### Grafana No Data

```
Problem: Dashboard shows no data
Solution:
- Adjust time range to "Last 5 minutes"
- Verify Prometheus datasource
- Check metrics exist in Prometheus
- Refresh dashboard
```

#### Prometheus Targets Down

```
Problem: Targets showing as DOWN
Solution:
- Verify service is running (docker ps)
- Check service port is accessible
- Verify network connectivity
- Check prometheus.yml configuration
```

### Getting Help

If issues persist:

1. **Check logs**: Most issues show up in logs
```powershell
# Docker logs
docker logs <container_name>

# Kubernetes logs
kubectl logs -n plant-classification <pod-name>
```

2. **Review documentation**:
   - README.md
   - AIRFLOW_GUIDE.md
   - MONITORING_GUIDE.md

3. **Search issues**: Check if similar issue exists

4. **Create issue**: Open GitHub issue with:
   - Error message
   - Steps to reproduce
   - Environment details
   - Logs

---

## 🎉 Conclusion

Congratulations! You've successfully set up and demonstrated all 10 MLOps objectives:

✅ **Data Pipeline** - Automated extraction and preprocessing  
✅ **Model Training** - FastAI ResNet34 classification  
✅ **S3 Storage** - MinIO artifact storage  
✅ **MLflow Tracking** - Comprehensive experiment tracking  
✅ **REST API** - FastAPI with health checks and metrics  
✅ **Web Application** - Streamlit interactive UI  
✅ **Kubernetes** - Container orchestration and deployment  
✅ **GitHub** - Professional version control  
✅ **Airflow** - Automated retraining pipeline  
✅ **Monitoring** - Prometheus + Grafana observability  

### Next Steps

- **Scale Up**: Increase replicas in Kubernetes
- **Production Deploy**: Deploy to cloud (AWS, GCP, Azure)
- **Enhance Monitoring**: Add custom metrics and alerts
- **CI/CD**: Implement full GitOps workflow
- **Security**: Add authentication and HTTPS
- **Performance**: Optimize model and API
- **Documentation**: Add API specs and architecture docs

### Additional Resources

- [FastAI Documentation](https://docs.fast.ai/)
- [MLflow Documentation](https://mlflow.org/docs/latest/index.html)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Airflow Documentation](https://airflow.apache.org/docs/)
- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)

---

**Good luck with your MLOps journey! 🚀**
