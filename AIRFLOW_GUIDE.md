# 🔄 Apache Airflow Retraining Pipeline

## Overview

This project includes an automated model retraining pipeline using Apache Airflow. The pipeline handles the complete workflow from data retrieval to model deployment.

## Pipeline Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                  RETRAINING PIPELINE                         │
└─────────────────────────────────────────────────────────────┘

1. Check for New Data
   ├─ Yes → Continue to step 2
   └─ No → Skip Retraining

2. Download New Data
   └─ Download images from configured sources

3. Validate Data Quality
   └─ Check image validity (>80% threshold)

4. Preprocess Data
   └─ Resize, normalize, create splits

5. Train Model
   └─ Train with MLflow tracking

6. Evaluate Model
   ├─ Compare with production model
   ├─ Improvement > 1% → Continue
   └─ Improvement ≤ 1% → Skip Deployment

7. Register Model
   └─ Register in MLflow Model Registry

8. Upload to S3
   └─ Store model in MinIO/S3

9. Build Docker Image
   └─ Build new API container

10. Update Kubernetes
    └─ Rolling deployment to cluster

11. Run Smoke Tests
    └─ Verify deployment health

12. Send Notification
    └─ Success/Failure notification
```

## DAG Structure

**DAG Name**: `plant_classification_retraining`

**Schedule**: Daily at 2:00 AM (`0 2 * * *`)

**Owner**: `mlops-team`

**Max Active Runs**: 1 (prevents overlapping runs)

**Retries**: 2 attempts with 5-minute delay

**Timeout**: 2 hours per task

## Tasks

### 1. check_new_data (BranchPythonOperator)
- **Purpose**: Determine if new data is available
- **Returns**: `download_new_data` or `skip_retraining`
- **Logic**:
  - Check for `.new_data_available` flag
  - Check metadata file age (< 24 hours)
  - Compare image count (> 10% increase)

### 2. download_new_data (PythonOperator)
- **Purpose**: Download new images
- **Returns**: Statistics (total images, timestamp)
- **XCom**: Pushes `download_stats`

### 3. validate_data (PythonOperator)
- **Purpose**: Validate image quality
- **Threshold**: 80% valid images
- **Raises**: ValueError if below threshold
- **XCom**: Pushes `validation_results`

### 4. preprocess_data (PythonOperator)
- **Purpose**: Preprocess images and create splits
- **Operations**:
  - Resize to (224, 224)
  - Normalize pixel values
  - Create train/val/test splits
- **XCom**: Pushes `processed_count`, `splits`

### 5. train_model (PythonOperator)
- **Purpose**: Train new model with MLflow
- **Parameters**:
  - Epochs: 10
  - Batch size: 32
  - Learning rate: 0.001
- **XCom**: Pushes `run_id`, `metrics`

### 6. evaluate_model (BranchPythonOperator)
- **Purpose**: Compare with production model
- **Threshold**: 1% improvement
- **Returns**: `register_model` or `skip_deployment`
- **XCom**: Pushes `improvement`, `detailed_metrics`

### 7. register_model (PythonOperator)
- **Purpose**: Register in MLflow Registry
- **Model Name**: `plant-classifier`
- **XCom**: Pushes `model_version`

### 8. upload_to_s3 (PythonOperator)
- **Purpose**: Upload model to S3/MinIO
- **XCom**: Pushes `s3_path`

### 9. build_docker_image (BashOperator)
- **Purpose**: Build new Docker image
- **Tags**: `plant-classifier-api:{{ ts_nodash }}`, `latest`

### 10. update_k8s_deployment (PythonOperator)
- **Purpose**: Deploy to Kubernetes
- **Operations**:
  - Update ConfigMap with model version
  - Rolling restart deployment
  - Wait for rollout completion (5min timeout)

### 11. run_smoke_tests (PythonOperator)
- **Purpose**: Verify deployment
- **Tests**:
  - Health endpoint check
  - API responsiveness

### 12. send_success_notification (PythonOperator)
- **Purpose**: Send success notification
- **Trigger**: All tasks succeeded
- **Future**: Email/Slack integration

### 13. send_failure_notification (PythonOperator)
- **Purpose**: Send failure notification
- **Trigger**: Any task failed
- **Future**: Email/Slack integration

## Setup Instructions

### 1. Prerequisites

```bash
# Required services running:
- Docker Desktop with Kubernetes
- MLflow server (http://localhost:5000)
- MinIO (http://localhost:9000)
- PostgreSQL for Airflow metadata
```

### 2. Start Airflow

```powershell
# Set Airflow UID (Linux/Mac)
echo -e "AIRFLOW_UID=$(id -u)" > .env

# Start Airflow services
docker-compose -f docker-compose.airflow.yml up -d

# Wait for initialization (1-2 minutes)
docker-compose -f docker-compose.airflow.yml logs -f airflow-init

# Check services
docker-compose -f docker-compose.airflow.yml ps
```

### 3. Access Airflow UI

1. Open browser: http://localhost:8080
2. Login:
   - **Username**: `airflow`
   - **Password**: `airflow`

### 4. Enable the DAG

1. Navigate to DAGs list
2. Find `plant_classification_retraining`
3. Toggle the switch to enable
4. Click on DAG name to view details

### 5. Trigger Manual Run (Optional)

```powershell
# Via UI: Click "Play" button on the DAG

# Or via CLI:
docker-compose -f docker-compose.airflow.yml exec airflow-webserver \
  airflow dags trigger plant_classification_retraining
```

## Configuration

### Environment Variables

Edit `airflow/airflow.env`:

```bash
# MLflow
MLFLOW_TRACKING_URI=http://mlflow-server:5000

# MinIO/S3
AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=minioadmin
S3_ENDPOINT_URL=http://minio:9000

# Kubernetes
KUBECONFIG=/root/.kube/config

# API
API_URL=http://plant-classifier.mlops.svc.cluster.local:8000

# Email (optional)
AIRFLOW__SMTP__SMTP_HOST=smtp.gmail.com
AIRFLOW__SMTP__SMTP_PORT=587
AIRFLOW__SMTP__SMTP_MAIL_FROM=airflow@example.com
```

### DAG Parameters

Edit `airflow/dags/plant_retraining_dag.py`:

```python
# Schedule
schedule_interval='0 2 * * *'  # Daily at 2 AM

# Training parameters
epochs=10
batch_size=32
learning_rate=0.001

# Improvement threshold
improvement_threshold=0.01  # 1%

# Quality threshold
quality_threshold=0.8  # 80%
```

## Monitoring

### View DAG Runs

1. Go to Airflow UI → DAGs
2. Click on DAG name
3. View:
   - **Graph View**: Visual workflow
   - **Tree View**: Historical runs
   - **Gantt**: Task timing
   - **Code**: DAG source code

### Check Task Logs

1. Click on task in Graph View
2. Click "Log" button
3. View real-time logs

### Monitor XCom Values

1. Click on task in Graph View
2. Click "XCom" button
3. View passed data between tasks

## Troubleshooting

### DAG Not Appearing

```powershell
# Check DAG syntax
docker-compose -f docker-compose.airflow.yml exec airflow-webserver \
  python /opt/airflow/dags/plant_retraining_dag.py

# Check logs
docker-compose -f docker-compose.airflow.yml logs airflow-scheduler
```

### Task Failures

**Common Issues**:

1. **Import Errors**
   - Check Python path in task
   - Verify dependencies installed

2. **Connection Errors**
   - Verify MLflow/MinIO/K8s accessibility
   - Check network connectivity

3. **Resource Errors**
   - Increase Docker memory
   - Reduce batch size

**Debug Steps**:
```powershell
# View task logs
# UI: Click task → View Log

# Execute task manually
docker-compose -f docker-compose.airflow.yml exec airflow-webserver \
  airflow tasks test plant_classification_retraining check_new_data 2025-10-28
```

### Database Issues

```powershell
# Reset database
docker-compose -f docker-compose.airflow.yml down -v
docker-compose -f docker-compose.airflow.yml up -d

# Check database connection
docker-compose -f docker-compose.airflow.yml exec postgres psql -U airflow -c "\l"
```

## Advanced Features

### Manual Data Trigger

Create a flag file to trigger retraining:

```powershell
# Create flag
New-Item -Path "data/raw/.new_data_available" -ItemType File

# DAG will detect and run on next schedule
```

### Custom Notifications

Edit `send_success_notification` and `send_failure_notification` tasks:

```python
def send_success_notification(**context):
    # Add Slack webhook
    import requests
    webhook_url = "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
    message = {...}
    requests.post(webhook_url, json=message)
    
    # Or email
    from airflow.utils.email import send_email
    send_email(
        to=['team@example.com'],
        subject='Model Retraining Successful',
        html_content=message
    )
```

### Add Model Tests

Add a new task before deployment:

```python
def run_model_tests(**context):
    """Run comprehensive model tests."""
    # Load model
    # Run test suite
    # Assert metrics
    pass

model_tests = PythonOperator(
    task_id='run_model_tests',
    python_callable=run_model_tests,
    dag=dag,
)

# Update dependencies
register_task >> model_tests >> upload_s3_task
```

## Production Recommendations

### 1. Secrets Management

Use Airflow Connections for sensitive data:

```python
from airflow.hooks.base_hook import BaseHook

# Get connection
conn = BaseHook.get_connection('minio_conn')
s3_access_key = conn.login
s3_secret_key = conn.password
```

### 2. Resource Allocation

Set resource limits in docker-compose:

```yaml
services:
  airflow-scheduler:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '1.0'
          memory: 2G
```

### 3. Monitoring

- Enable Airflow metrics export
- Set up Prometheus scraping
- Create Grafana dashboards
- Configure alerting rules

### 4. Data Versioning

Integrate with DVC:

```python
def version_data(**context):
    """Version data with DVC."""
    import subprocess
    subprocess.run(['dvc', 'add', 'data/processed'])
    subprocess.run(['git', 'add', 'data/processed.dvc'])
    subprocess.run(['git', 'commit', '-m', 'Update data'])
```

### 5. Model Validation

Add A/B testing before full deployment:

```python
def canary_deployment(**context):
    """Deploy to subset of pods first."""
    # Deploy to 20% of pods
    # Monitor metrics
    # Roll out to all if successful
    pass
```

## Stopping Airflow

```powershell
# Stop all services
docker-compose -f docker-compose.airflow.yml down

# Stop and remove volumes (cleans database)
docker-compose -f docker-compose.airflow.yml down -v
```

## Integration with Main Stack

To run Airflow with the full MLOps stack:

```powershell
# Start full stack
docker-compose -f docker-compose.yml up -d
docker-compose -f docker-compose.mlflow.yml up -d
docker-compose -f docker-compose.airflow.yml up -d

# Or create a master compose file
docker-compose -f docker-compose.full-stack.yml up -d
```

## Useful Commands

```powershell
# List DAGs
docker-compose -f docker-compose.airflow.yml exec airflow-webserver airflow dags list

# Trigger DAG
docker-compose -f docker-compose.airflow.yml exec airflow-webserver \
  airflow dags trigger plant_classification_retraining

# Check DAG status
docker-compose -f docker-compose.airflow.yml exec airflow-webserver \
  airflow dags state plant_classification_retraining 2025-10-28

# List task instances
docker-compose -f docker-compose.airflow.yml exec airflow-webserver \
  airflow tasks list plant_classification_retraining

# View connections
docker-compose -f docker-compose.airflow.yml exec airflow-webserver \
  airflow connections list

# View variables
docker-compose -f docker-compose.airflow.yml exec airflow-webserver \
  airflow variables list
```

## Resources

- **Airflow Documentation**: https://airflow.apache.org/docs/
- **DAG Best Practices**: https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html
- **MLflow Integration**: https://mlflow.org/docs/latest/tracking.html

---

## Summary

You now have a fully automated retraining pipeline that:
- ✅ Checks for new data daily
- ✅ Trains models with MLflow tracking
- ✅ Validates improvements before deployment
- ✅ Deploys to Kubernetes automatically
- ✅ Runs smoke tests
- ✅ Sends notifications

**Schedule**: Daily at 2:00 AM  
**Manual Trigger**: Available via UI or CLI  
**Monitoring**: Airflow UI at http://localhost:8080

🎉 **Bonus Objective Complete!**
