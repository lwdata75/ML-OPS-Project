"""
MLflow Tracking Module
Handles experiment tracking, model logging, and versioning with MLflow
"""

import mlflow
import mlflow.pytorch
from mlflow.models.signature import infer_signature
import logging
from pathlib import Path
import yaml
import json
import torch
from datetime import datetime
from typing import Dict, Any, Optional
import numpy as np
from PIL import Image

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MLflowTracker:
    """
    MLflow experiment tracking and model registry manager
    """
    
    def __init__(self, config_path: str = 'configs/config.yaml'):
        """
        Initialize MLflow tracker
        
        Args:
            config_path: Path to configuration file
        """
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.mlflow_config = self.config['mlflow']
        self.tracking_uri = self.mlflow_config['tracking_uri']
        self.experiment_name = self.mlflow_config['experiment_name']
        
        # Set tracking URI
        mlflow.set_tracking_uri(self.tracking_uri)
        logger.info(f"MLflow tracking URI: {self.tracking_uri}")
        
        # Set or create experiment
        try:
            experiment = mlflow.get_experiment_by_name(self.experiment_name)
            if experiment is None:
                experiment_id = mlflow.create_experiment(
                    self.experiment_name,
                    artifact_location=self.mlflow_config.get('artifact_location')
                )
                logger.info(f"Created new experiment: {self.experiment_name} (ID: {experiment_id})")
            else:
                experiment_id = experiment.experiment_id
                logger.info(f"Using existing experiment: {self.experiment_name} (ID: {experiment_id})")
            
            mlflow.set_experiment(self.experiment_name)
        except Exception as e:
            logger.warning(f"Could not connect to MLflow server: {e}")
            logger.info("Will attempt to start run anyway...")
    
    def start_run(self, run_name: Optional[str] = None, tags: Optional[Dict[str, str]] = None):
        """
        Start a new MLflow run
        
        Args:
            run_name: Name for the run
            tags: Additional tags for the run
            
        Returns:
            MLflow run object
        """
        if run_name is None:
            run_name = f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        default_tags = {
            'project': self.config['project']['name'],
            'version': self.config['project']['version'],
            'framework': 'fastai',
            'device': 'cuda' if torch.cuda.is_available() else 'cpu'
        }
        
        if tags:
            default_tags.update(tags)
        
        run = mlflow.start_run(run_name=run_name, tags=default_tags)
        logger.info(f"Started MLflow run: {run_name} (ID: {run.info.run_id})")
        
        return run
    
    def log_params(self, params: Dict[str, Any]):
        """
        Log parameters to MLflow
        
        Args:
            params: Dictionary of parameters to log
        """
        try:
            for key, value in params.items():
                if isinstance(value, (dict, list)):
                    mlflow.log_param(key, json.dumps(value))
                else:
                    mlflow.log_param(key, value)
            logger.info(f"Logged {len(params)} parameters")
        except Exception as e:
            logger.error(f"Error logging parameters: {e}")
    
    def log_metrics(self, metrics: Dict[str, float], step: Optional[int] = None):
        """
        Log metrics to MLflow
        
        Args:
            metrics: Dictionary of metrics to log
            step: Optional step number for time series metrics
        """
        try:
            for key, value in metrics.items():
                if isinstance(value, (int, float, np.number)):
                    mlflow.log_metric(key, float(value), step=step)
            logger.info(f"Logged {len(metrics)} metrics")
        except Exception as e:
            logger.error(f"Error logging metrics: {e}")
    
    def log_training_metrics(self, epoch: int, train_loss: float, val_loss: float, 
                            val_accuracy: float, val_error_rate: float):
        """
        Log training metrics for a specific epoch
        
        Args:
            epoch: Epoch number
            train_loss: Training loss
            val_loss: Validation loss
            val_accuracy: Validation accuracy
            val_error_rate: Validation error rate
        """
        metrics = {
            'train_loss': train_loss,
            'val_loss': val_loss,
            'val_accuracy': val_accuracy,
            'val_error_rate': val_error_rate,
            'val_accuracy_pct': val_accuracy * 100
        }
        self.log_metrics(metrics, step=epoch)
    
    def log_dataset_info(self, train_size: int, val_size: int, test_size: int, 
                        class_distribution: Dict[str, int]):
        """
        Log dataset information
        
        Args:
            train_size: Number of training samples
            val_size: Number of validation samples
            test_size: Number of test samples
            class_distribution: Dictionary with class distribution
        """
        dataset_params = {
            'train_size': train_size,
            'val_size': val_size,
            'test_size': test_size,
            'total_size': train_size + val_size + test_size,
            'num_classes': len(class_distribution)
        }
        
        # Log class distribution
        for class_name, count in class_distribution.items():
            dataset_params[f'class_{class_name}_count'] = count
        
        self.log_params(dataset_params)
        logger.info("Logged dataset information")
    
    def log_model_config(self, model_config: Dict[str, Any]):
        """
        Log model configuration
        
        Args:
            model_config: Dictionary with model configuration
        """
        self.log_params(model_config)
        logger.info("Logged model configuration")
    
    def log_artifact(self, local_path: str, artifact_path: Optional[str] = None):
        """
        Log an artifact to MLflow
        
        Args:
            local_path: Local path to the artifact
            artifact_path: Optional path within the artifact directory
        """
        try:
            mlflow.log_artifact(local_path, artifact_path)
            logger.info(f"Logged artifact: {local_path}")
        except Exception as e:
            logger.error(f"Error logging artifact: {e}")
    
    def log_model(self, model_path: str, model_type: str = "fastai",
                  metadata: Optional[Dict[str, Any]] = None,
                  signature=None):
        """
        Log a model to MLflow
        
        Args:
            model_path: Path to the model file
            model_type: Type of model (fastai, pytorch, etc.)
            metadata: Additional metadata to log with the model
            signature: Model signature for input/output schema
        """
        try:
            # Log the model file as an artifact
            mlflow.log_artifact(model_path, artifact_path="model")
            
            # Log metadata if provided
            if metadata:
                metadata_path = Path(model_path).parent / f"{Path(model_path).stem}_metadata.json"
                with open(metadata_path, 'w') as f:
                    json.dump(metadata, f, indent=2)
                mlflow.log_artifact(str(metadata_path), artifact_path="model")
            
            logger.info(f"Logged model: {model_path}")
            
        except Exception as e:
            logger.error(f"Error logging model: {e}")
    
    def register_model(self, model_uri: str, model_name: str, 
                      tags: Optional[Dict[str, str]] = None):
        """
        Register a model in MLflow Model Registry
        
        Args:
            model_uri: URI to the model in MLflow
            model_name: Name for the registered model
            tags: Optional tags for the model version
            
        Returns:
            ModelVersion object
        """
        try:
            model_version = mlflow.register_model(model_uri, model_name)
            logger.info(f"Registered model: {model_name} (Version: {model_version.version})")
            
            # Add tags if provided
            if tags:
                client = mlflow.tracking.MlflowClient()
                for key, value in tags.items():
                    client.set_model_version_tag(
                        model_name, 
                        model_version.version, 
                        key, 
                        value
                    )
            
            return model_version
        except Exception as e:
            logger.error(f"Error registering model: {e}")
            return None
    
    def end_run(self):
        """End the current MLflow run"""
        try:
            mlflow.end_run()
            logger.info("Ended MLflow run")
        except Exception as e:
            logger.error(f"Error ending run: {e}")
    
    def log_confusion_matrix(self, confusion_matrix: np.ndarray, class_names: list):
        """
        Log confusion matrix as artifact
        
        Args:
            confusion_matrix: Confusion matrix array
            class_names: List of class names
        """
        try:
            import matplotlib.pyplot as plt
            import seaborn as sns
            
            plt.figure(figsize=(8, 6))
            sns.heatmap(confusion_matrix, annot=True, fmt='d', 
                       xticklabels=class_names, yticklabels=class_names,
                       cmap='Blues')
            plt.ylabel('True Label')
            plt.xlabel('Predicted Label')
            plt.title('Confusion Matrix')
            
            # Save and log
            cm_path = 'confusion_matrix.png'
            plt.savefig(cm_path, bbox_inches='tight', dpi=150)
            plt.close()
            
            mlflow.log_artifact(cm_path, artifact_path="plots")
            Path(cm_path).unlink()  # Clean up
            
            logger.info("Logged confusion matrix")
        except Exception as e:
            logger.error(f"Error logging confusion matrix: {e}")
    
    def get_best_run(self, metric: str = "val_accuracy", ascending: bool = False):
        """
        Get the best run from the experiment
        
        Args:
            metric: Metric to sort by
            ascending: Whether to sort in ascending order
            
        Returns:
            Best run information
        """
        try:
            experiment = mlflow.get_experiment_by_name(self.experiment_name)
            if experiment is None:
                logger.warning(f"Experiment {self.experiment_name} not found")
                return None
            
            runs = mlflow.search_runs(
                experiment_ids=[experiment.experiment_id],
                order_by=[f"metrics.{metric} {'ASC' if ascending else 'DESC'}"]
            )
            
            if len(runs) > 0:
                best_run = runs.iloc[0]
                logger.info(f"Best run: {best_run['run_id']} with {metric}={best_run[f'metrics.{metric}']}")
                return best_run
            else:
                logger.warning("No runs found")
                return None
                
        except Exception as e:
            logger.error(f"Error getting best run: {e}")
            return None
    
    def compare_runs(self, run_ids: list, metrics: list):
        """
        Compare multiple runs
        
        Args:
            run_ids: List of run IDs to compare
            metrics: List of metrics to compare
            
        Returns:
            DataFrame with comparison
        """
        try:
            runs_data = []
            
            for run_id in run_ids:
                run = mlflow.get_run(run_id)
                run_info = {
                    'run_id': run_id,
                    'run_name': run.data.tags.get('mlflow.runName', 'Unknown'),
                    'start_time': run.info.start_time
                }
                
                for metric in metrics:
                    run_info[metric] = run.data.metrics.get(metric, None)
                
                runs_data.append(run_info)
            
            import pandas as pd
            comparison_df = pd.DataFrame(runs_data)
            logger.info(f"Compared {len(run_ids)} runs")
            
            return comparison_df
            
        except Exception as e:
            logger.error(f"Error comparing runs: {e}")
            return None


def track_training(trainer, tracker: MLflowTracker, run_name: Optional[str] = None):
    """
    Wrapper function to track training with MLflow
    
    Args:
        trainer: ModelTrainer instance
        tracker: MLflowTracker instance
        run_name: Optional name for the run
        
    Returns:
        Tuple of (model_path, metrics, run_id)
    """
    # Start MLflow run
    run = tracker.start_run(run_name=run_name)
    run_id = run.info.run_id
    
    try:
        # Log configuration
        tracker.log_model_config(trainer.model_config)
        tracker.log_params({
            'batch_size': trainer.data_config['batch_size'],
            'image_size': trainer.data_config['image_size'],
            'train_split': trainer.data_config['train_split'],
            'val_split': trainer.data_config['val_split'],
            'random_seed': trainer.data_config['random_seed']
        })
        
        # Load data
        logger.info("Loading data...")
        dls = trainer.load_data()
        
        # Log dataset info
        tracker.log_dataset_info(
            train_size=len(dls.train_ds),
            val_size=len(dls.valid_ds),
            test_size=0,  # We'll add test set later
            class_distribution={
                str(cls): sum(1 for _, y in dls.train_ds if y == i) 
                for i, cls in enumerate(dls.vocab)
            }
        )
        
        # Create learner
        logger.info("Creating learner...")
        learn = trainer.create_learner(dls)
        
        # Train model - we'll capture metrics during training
        logger.info("Training model...")
        recorder = trainer.train(learn)
        
        # Log training metrics
        for i, values in enumerate(recorder.values):
            if len(values) >= 4:
                tracker.log_training_metrics(
                    epoch=i,
                    train_loss=float(values[0]),
                    val_loss=float(values[1]),
                    val_accuracy=float(values[2]),
                    val_error_rate=float(values[3])
                )
        
        # Evaluate model
        logger.info("Evaluating model...")
        metrics = trainer.evaluate(learn)
        
        # Log final metrics
        tracker.log_metrics({
            'final_val_loss': metrics['val_loss'],
            'final_val_accuracy': metrics['val_accuracy'],
            'final_val_error_rate': metrics['val_error_rate']
        })
        
        # Save model
        logger.info("Saving model...")
        model_path, metadata_path = trainer.save_model(learn, metrics)
        
        # Log model and artifacts
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        tracker.log_model(str(model_path), metadata=metadata)
        tracker.log_artifact(str(metadata_path), artifact_path="metadata")
        
        logger.info("Training tracked successfully!")
        
        return model_path, metrics, run_id
        
    except Exception as e:
        logger.error(f"Error during tracked training: {e}")
        raise
    finally:
        # End MLflow run
        tracker.end_run()


if __name__ == "__main__":
    # Test MLflow connection
    tracker = MLflowTracker()
    logger.info("MLflow tracker initialized successfully")


def register_model_version(run_id: str, model_name: str, metrics: Dict) -> int:
    """
    Register a model version in MLflow Model Registry.
    
    Args:
        run_id: MLflow run ID
        model_name: Name of the model
        metrics: Model metrics
        
    Returns:
        Model version number
    """
    try:
        import mlflow
        from mlflow.tracking import MlflowClient
        
        client = MlflowClient()
        
        # Register model
        model_uri = f"runs:/{run_id}/model"
        
        try:
            # Create registered model if it doesn't exist
            client.create_registered_model(model_name)
            logger.info(f"Created registered model: {model_name}")
        except:
            logger.info(f"Model {model_name} already exists")
        
        # Create model version
        model_version = client.create_model_version(
            name=model_name,
            source=model_uri,
            run_id=run_id
        )
        
        version = model_version.version
        
        # Add description
        description = f"Validation Accuracy: {metrics.get('val_accuracy', 0):.4f}"
        client.update_model_version(
            name=model_name,
            version=version,
            description=description
        )
        
        logger.info(f"Registered model version {version} for {model_name}")
        return version
        
    except Exception as e:
        logger.error(f"Error registering model: {e}")
        raise
