"""
Plant Classification Model Retraining DAG

This DAG automates the complete retraining pipeline:
1. Check for new data
2. Download and validate new images
3. Preprocess data
4. Train new model with MLflow
5. Evaluate model performance
6. Register model if improved
7. Deploy to Kubernetes
8. Send notifications

Schedule: Daily at 2 AM
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator, BranchPythonOperator
from airflow.operators.bash import BashOperator
from airflow.operators.dummy import DummyOperator
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.utils.trigger_rule import TriggerRule
import os
import sys
import logging

# Add project root to path
PROJECT_ROOT = os.getenv('PROJECT_ROOT', '/app')
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
    
# Also add src directory if it exists
SRC_PATH = os.path.join(PROJECT_ROOT, 'src')
if os.path.exists(SRC_PATH) and SRC_PATH not in sys.path:
    sys.path.insert(0, SRC_PATH)

# Default arguments
default_args = {
    'owner': 'mlops-team',
    'depends_on_past': False,
    'start_date': datetime(2025, 10, 28),
    'email': ['mlops@example.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'execution_timeout': timedelta(hours=2),
}

# DAG definition
dag = DAG(
    'plant_classification_retraining',
    default_args=default_args,
    description='Automated model retraining and deployment pipeline',
    schedule_interval='0 2 * * *',  # Daily at 2 AM
    catchup=False,
    max_active_runs=1,
    tags=['ml', 'retraining', 'plant-classification'],
)


# Task 1: Check for new data
def check_new_data(**context):
    """Check if new data is available for training."""
    import os
    from pathlib import Path
    
    logging.info("Checking for new data...")
    
    try:
        # Check for new data flag in the mounted project directory
        flag_path = Path('/app/data/.new_data_available')
        
        if flag_path.exists():
            logging.info(f"New data flag found at {flag_path}")
            return 'download_new_data'
        else:
            logging.info(f"No new data flag at {flag_path}")
            return 'skip_retraining'
            
    except Exception as e:
        logging.error(f"Error checking for new data: {e}")
        logging.info("Skipping retraining due to error")
        return 'skip_retraining'


check_data = BranchPythonOperator(
    task_id='check_new_data',
    python_callable=check_new_data,
    provide_context=True,
    dag=dag,
)


# Task 2: Download new data
def download_new_data(**context):
    """Download new images from configured sources."""
    from src.data.extract import download_new_images
    
    logging.info("Downloading new images...")
    stats = download_new_images()
    
    logging.info(f"Downloaded {stats['total']} new images")
    context['task_instance'].xcom_push(key='download_stats', value=stats)
    
    return stats['total']


download_data = PythonOperator(
    task_id='download_new_data',
    python_callable=download_new_data,
    provide_context=True,
    dag=dag,
)


# Task 3: Validate data quality
def validate_data(**context):
    """Validate downloaded images for quality and correctness."""
    from src.data.preprocess import validate_images
    
    logging.info("Validating image quality...")
    validation_results = validate_images()
    
    if validation_results['valid_ratio'] < 0.8:
        raise ValueError(f"Data quality too low: {validation_results['valid_ratio']:.2%}")
    
    logging.info(f"Data validation passed: {validation_results['valid_images']} valid images")
    context['task_instance'].xcom_push(key='validation_results', value=validation_results)


validate_data_task = PythonOperator(
    task_id='validate_data',
    python_callable=validate_data,
    provide_context=True,
    dag=dag,
)


# Task 4: Preprocess data
def preprocess_data(**context):
    """Preprocess images and create train/val/test splits."""
    from src.data.preprocess import preprocess_all_images, create_data_splits
    
    logging.info("Preprocessing images...")
    processed_count = preprocess_all_images()
    
    logging.info("Creating data splits...")
    splits = create_data_splits()
    
    context['task_instance'].xcom_push(key='processed_count', value=processed_count)
    context['task_instance'].xcom_push(key='splits', value=splits)
    
    logging.info(f"Preprocessed {processed_count} images")
    return processed_count


preprocess_task = PythonOperator(
    task_id='preprocess_data',
    python_callable=preprocess_data,
    provide_context=True,
    dag=dag,
)


# Task 5: Train new model
def train_model(**context):
    """Train new model with MLflow tracking."""
    from src.models.train import train_model_with_mlflow
    
    logging.info("Training new model...")
    run_id, metrics = train_model_with_mlflow(
        epochs=10,
        batch_size=32,
        learning_rate=0.001
    )
    
    context['task_instance'].xcom_push(key='run_id', value=run_id)
    context['task_instance'].xcom_push(key='metrics', value=metrics)
    
    logging.info(f"Training complete. MLflow Run ID: {run_id}")
    logging.info(f"Validation accuracy: {metrics['val_accuracy']:.4f}")
    
    return metrics['val_accuracy']


train_task = PythonOperator(
    task_id='train_model',
    python_callable=train_model,
    provide_context=True,
    dag=dag,
)


# Task 6: Evaluate model performance
def evaluate_model(**context):
    """Evaluate new model and compare with production model."""
    from src.models.train import evaluate_model, get_production_metrics
    
    ti = context['task_instance']
    new_metrics = ti.xcom_pull(task_ids='train_model', key='metrics')
    
    logging.info("Evaluating new model...")
    detailed_metrics = evaluate_model()
    
    # Compare with production model
    prod_metrics = get_production_metrics()
    
    improvement = new_metrics['val_accuracy'] - prod_metrics.get('val_accuracy', 0)
    
    context['task_instance'].xcom_push(key='improvement', value=improvement)
    context['task_instance'].xcom_push(key='detailed_metrics', value=detailed_metrics)
    
    logging.info(f"Model improvement: {improvement:+.4f}")
    
    # Decide if model should be deployed
    if improvement > 0.01:  # 1% improvement threshold
        return 'register_model'
    else:
        return 'skip_deployment'


evaluate_task = BranchPythonOperator(
    task_id='evaluate_model',
    python_callable=evaluate_model,
    provide_context=True,
    dag=dag,
)


# Task 7: Register model in MLflow
def register_model(**context):
    """Register new model in MLflow Model Registry."""
    from src.tracking.mlflow_tracker import register_model_version
    
    ti = context['task_instance']
    run_id = ti.xcom_pull(task_ids='train_model', key='run_id')
    metrics = ti.xcom_pull(task_ids='train_model', key='metrics')
    
    logging.info(f"Registering model from run {run_id}...")
    model_version = register_model_version(
        run_id=run_id,
        model_name='plant-classifier',
        metrics=metrics
    )
    
    context['task_instance'].xcom_push(key='model_version', value=model_version)
    
    logging.info(f"Model registered as version {model_version}")


register_task = PythonOperator(
    task_id='register_model',
    python_callable=register_model,
    provide_context=True,
    dag=dag,
)


# Task 8: Upload model to S3
def upload_to_s3(**context):
    """Upload trained model to S3/MinIO."""
    from src.storage.s3_storage import upload_model_to_s3
    
    ti = context['task_instance']
    model_version = ti.xcom_pull(task_ids='register_model', key='model_version')
    
    logging.info("Uploading model to S3...")
    s3_path = upload_model_to_s3(
        model_path='models/plant_classifier_final.pkl',
        version=model_version
    )
    
    context['task_instance'].xcom_push(key='s3_path', value=s3_path)
    
    logging.info(f"Model uploaded to {s3_path}")


upload_s3_task = PythonOperator(
    task_id='upload_to_s3',
    python_callable=upload_to_s3,
    provide_context=True,
    dag=dag,
)


# Task 9: Build new Docker image
build_docker = BashOperator(
    task_id='build_docker_image',
    bash_command="""
    cd {{ params.project_root }} && \
    docker build -t plant-classifier-api:{{ ts_nodash }} -f Dockerfile.api . && \
    docker tag plant-classifier-api:{{ ts_nodash }} plant-classifier-api:latest
    """,
    params={'project_root': PROJECT_ROOT},
    dag=dag,
)


# Task 10: Update Kubernetes deployment
def update_k8s_deployment(**context):
    """Update Kubernetes deployment with new model."""
    import subprocess
    
    ti = context['task_instance']
    model_version = ti.xcom_pull(task_ids='register_model', key='model_version')
    
    logging.info(f"Updating Kubernetes deployment with model version {model_version}...")
    
    # Update ConfigMap with new model version
    subprocess.run([
        'kubectl', 'set', 'env', 
        'deployment/plant-classifier',
        f'MODEL_VERSION={model_version}',
        '-n', 'mlops'
    ], check=True)
    
    # Rolling restart
    subprocess.run([
        'kubectl', 'rollout', 'restart',
        'deployment/plant-classifier',
        '-n', 'mlops'
    ], check=True)
    
    # Wait for rollout
    subprocess.run([
        'kubectl', 'rollout', 'status',
        'deployment/plant-classifier',
        '-n', 'mlops',
        '--timeout=5m'
    ], check=True)
    
    logging.info("Kubernetes deployment updated successfully")


update_k8s_task = PythonOperator(
    task_id='update_k8s_deployment',
    python_callable=update_k8s_deployment,
    provide_context=True,
    dag=dag,
)


# Task 11: Run smoke tests
def run_smoke_tests(**context):
    """Run smoke tests against deployed API."""
    import requests
    import time
    
    api_url = os.getenv('API_URL', 'http://localhost:30800')
    
    logging.info("Running smoke tests...")
    
    # Wait for deployment
    time.sleep(30)
    
    # Test health endpoint
    response = requests.get(f'{api_url}/health', timeout=10)
    assert response.status_code == 200, "Health check failed"
    
    health_data = response.json()
    assert health_data['status'] == 'healthy', "API not healthy"
    
    logging.info("Smoke tests passed!")


smoke_tests = PythonOperator(
    task_id='run_smoke_tests',
    python_callable=run_smoke_tests,
    provide_context=True,
    dag=dag,
)


# Task 12: Send success notification
def send_success_notification(**context):
    """Send notification about successful retraining."""
    ti = context['task_instance']
    metrics = ti.xcom_pull(task_ids='train_model', key='metrics')
    improvement = ti.xcom_pull(task_ids='evaluate_model', key='improvement')
    model_version = ti.xcom_pull(task_ids='register_model', key='model_version')
    
    message = f"""
    ✅ Model Retraining Successful!
    
    Model Version: {model_version}
    Validation Accuracy: {metrics['val_accuracy']:.4f}
    Improvement: {improvement:+.4f}
    
    The new model has been deployed to production.
    """
    
    logging.info(message)
    # TODO: Implement email/Slack notification
    print(message)


success_notification = PythonOperator(
    task_id='send_success_notification',
    python_callable=send_success_notification,
    provide_context=True,
    trigger_rule=TriggerRule.ALL_SUCCESS,
    dag=dag,
)


# Task 13: Send failure notification
def send_failure_notification(**context):
    """Send notification about failed retraining."""
    message = """
    ❌ Model Retraining Failed!
    
    Please check the Airflow logs for details.
    """
    
    logging.error(message)
    # TODO: Implement email/Slack notification
    print(message)


failure_notification = PythonOperator(
    task_id='send_failure_notification',
    python_callable=send_failure_notification,
    provide_context=True,
    trigger_rule=TriggerRule.ONE_FAILED,
    dag=dag,
)


# Dummy tasks for branching
skip_retraining = DummyOperator(
    task_id='skip_retraining',
    dag=dag,
)

skip_deployment = DummyOperator(
    task_id='skip_deployment',
    dag=dag,
)

pipeline_complete = DummyOperator(
    task_id='pipeline_complete',
    trigger_rule=TriggerRule.NONE_FAILED_MIN_ONE_SUCCESS,
    dag=dag,
)


# Define task dependencies
check_data >> [download_data, skip_retraining]

download_data >> validate_data_task >> preprocess_task >> train_task >> evaluate_task

evaluate_task >> [register_task, skip_deployment]

register_task >> upload_s3_task >> build_docker >> update_k8s_task >> smoke_tests

[smoke_tests, skip_retraining, skip_deployment] >> pipeline_complete

pipeline_complete >> [success_notification, failure_notification]
