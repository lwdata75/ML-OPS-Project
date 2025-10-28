# Plant Classification MLOps Project

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAI](https://img.shields.io/badge/FastAI-2.7+-orange.svg)](https://www.fast.ai/)
[![MLflow](https://img.shields.io/badge/MLflow-2.8+-blue.svg)](https://mlflow.org/)
[![Docker](https://img.shields.io/badge/Docker-Latest-blue.svg)](https://www.docker.com/)

A complete MLOps pipeline for binary image classification (Dandelion vs Grass) implementing best practices for ML lifecycle management, continuous training, and production deployment.

## 🎯 Project Objectives

This project implements a comprehensive MLOps solution covering:

1. ✅ **Data Extraction & Preprocessing**: Download, clean, and prepare images
2. **Model Training**: Deep learning classification with MLflow tracking
3. **Model Storage**: Save models to S3/Minio
4. **API Development**: FastAPI prediction service
5. **WebApp**: Streamlit/Gradio interface
6. **Dockerization & Deployment**: Kubernetes deployment with CI/CD
7. **Orchestration**: Airflow pipelines for retraining
8. **Monitoring**: Prometheus + Grafana monitoring stack
9. **Feature Store**: Centralized feature management
10. **Continuous Training**: Automated retraining triggers

## 📁 Project Structure

```
ML Project/
├── src/                          # Source code
│   ├── data/                     # Data processing modules
│   │   ├── extract.py           # Image download & extraction
│   │   ├── preprocess.py        # Image preprocessing & augmentation
│   │   └── database.py          # Database management
│   ├── models/                   # Model training & inference
│   ├── api/                      # FastAPI application
│   └── webapp/                   # Streamlit/Gradio webapp
├── data/                         # Data storage
│   ├── raw/                     # Downloaded images
│   ├── processed/               # Preprocessed images
│   ├── feature_store/           # Feature storage
│   └── splits/                  # Train/val/test splits
├── models/                       # Trained models
├── configs/                      # Configuration files
│   └── config.yaml              # Main configuration
├── airflow/                      # Airflow DAGs
│   └── dags/                    # Pipeline definitions
├── docker/                       # Docker configurations
│   ├── prometheus/              # Prometheus config
│   └── grafana/                 # Grafana dashboards
├── kubernetes/                   # K8s manifests
├── tests/                        # Unit & integration tests
├── docs/                         # Documentation
├── .github/                      # GitHub Actions CI/CD
│   └── workflows/
├── docker-compose.yml           # Dev environment setup
├── requirements.txt             # Python dependencies
├── run_data_pipeline.py         # Data pipeline script
└── README.md                    # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Docker & Docker Compose
- Git
- (Optional) Kubernetes cluster (Docker Desktop / Minikube)

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd "ML Project"
```

### 2. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 3. Start Development Environment

```bash
# Start all services (PostgreSQL, MinIO, MLflow, Airflow, Prometheus, Grafana)
docker-compose up -d

# Check service status
docker-compose ps
```

**Service URLs:**
- 🗄️ PostgreSQL: `localhost:5432`
- 📦 MinIO Console: `http://localhost:9001` (minioadmin/minioadmin)
- 📊 MLflow UI: `http://localhost:5000`
- 🔄 Airflow UI: `http://localhost:8080` (admin/admin)
- 📈 Prometheus: `http://localhost:9090`
- 📊 Grafana: `http://localhost:3000` (admin/admin)

### 4. Run Data Extraction & Preprocessing (Objective 1)

```bash
# Run the complete data pipeline
python run_data_pipeline.py

# Or with custom config
python run_data_pipeline.py --config configs/config.yaml
```

This will:
- ✅ Download images from `dandelion.csv` and `grass.csv`
- ✅ Validate and clean images
- ✅ Resize to 224x224
- ✅ Create train/val/test splits (80/10/10)
- ✅ Initialize PostgreSQL database
- ✅ Generate metadata and statistics

## 📊 Data Pipeline Details

### Image Extraction (`src/data/extract.py`)

Features:
- **Async Downloads**: Concurrent image downloading with aiohttp
- **Retry Logic**: Exponential backoff on failures
- **Validation**: Image format and integrity checks
- **Error Handling**: Graceful handling of broken URLs
- **Progress Tracking**: Real-time download progress with tqdm
- **Statistics**: Detailed success/failure metrics

### Image Preprocessing (`src/data/preprocess.py`)

Features:
- **Image Validation**: Size, format, and corruption checks
- **Standardization**: Resize to 224x224, RGB conversion
- **Quality Control**: Remove invalid/corrupted images
- **Data Splits**: Stratified train/val/test splits
- **PyTorch Dataset**: Ready-to-use Dataset class
- **Transforms**: Training augmentation & validation pipelines

### Database Management (`src/data/database.py`)

Schema: `plants_data` table
```sql
- id: Primary key
- url_source: Original image URL
- url_s3: S3/MinIO storage URL
- label: dandelion / grass
- local_path: Local file path
- processed_path: Processed file path
- status: pending / success / failed
- created_at: Timestamp
- updated_at: Timestamp
- metadata: JSON for additional info
```

## 🛠️ Configuration

All settings are centralized in `configs/config.yaml`:

```yaml
# Key configurations
data_processing:
  image_size: [224, 224]
  batch_size: 32
  train_split: 0.8
  val_split: 0.1
  test_split: 0.1
  max_download_retries: 3
  download_timeout: 30

database:
  host: localhost
  port: 5432
  name: plants_db
  user: plants_user
  password: plants_password

s3:
  endpoint: http://localhost:9000
  bucket_name: plant-models
  access_key: minioadmin
  secret_key: minioadmin

mlflow:
  tracking_uri: http://localhost:5000
  experiment_name: plant-classification
```

## 📈 Expected Results (Objective 1)

After running the data pipeline, you should see:

```
Download Statistics:
  Total URLs: 1463
  Success: ~1200-1300
  Failed: ~100-200
  Success Rate: ~85-90%

Preprocessing Statistics:
  Valid images: ~1200
  Invalid/Corrupted: ~50
  Valid Rate: ~95%

Data Splits:
  Training: ~960 images
  Validation: ~120 images
  Test: ~120 images
```

## 🐳 Docker Services

### Development Environment

The `docker-compose.yml` provides:

1. **PostgreSQL**: Relational database for metadata
2. **MinIO**: S3-compatible object storage
3. **MLflow**: Experiment tracking & model registry
4. **Airflow**: Workflow orchestration (webserver + scheduler)
5. **Prometheus**: Metrics collection
6. **Grafana**: Monitoring dashboards

### Useful Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f [service-name]

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Restart a service
docker-compose restart [service-name]
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_extract.py
```

## 📝 Next Steps (Upcoming Objectives)

- [ ] **Objective 2**: Model training with FastAI/PyTorch
- [ ] **Objective 3**: Model storage to S3/MinIO
- [ ] **Objective 4**: MLflow experiment tracking
- [ ] **Objective 5**: FastAPI prediction service
- [ ] **Objective 6**: Streamlit/Gradio webapp
- [ ] **Objective 7**: Kubernetes deployment
- [ ] **Objective 8**: GitHub repository setup
- [ ] **Objective 9**: Airflow retraining pipeline
- [ ] **Objective 10**: Monitoring setup
- [ ] **Objective 11**: Feature store implementation
- [ ] **Objective 12**: Load testing with Locust
- [ ] **Objective 13**: Continuous training triggers

## 🤝 Contributing

This is an educational MLOps project following best practices:
- Clean, modular code
- Comprehensive documentation
- Type hints and docstrings
- Error handling and logging
- Unit and integration tests

## 📄 License

Educational project - Albert School MLOps Bootcamp

## 👥 Team

[Add your team members here]

---

**Status**: ✅ Objective 1 Complete - Data Extraction & Preprocessing
**Next**: 🚧 Objective 2 - Model Training
