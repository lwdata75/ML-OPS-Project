"""
Train model with MLflow tracking
"""

import sys
from pathlib import Path
import logging
import argparse

# Add src to path
sys.path.append(str(Path(__file__).parent))

from src.models.train import ModelTrainer
from src.tracking.mlflow_tracker import MLflowTracker, track_training

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main(config_path: str = 'configs/config.yaml', run_name: str = None):
    """
    Main training pipeline with MLflow tracking
    
    Args:
        config_path: Path to configuration file
        run_name: Optional name for the MLflow run
    """
    logger.info("=" * 60)
    logger.info("STARTING MODEL TRAINING WITH MLFLOW TRACKING")
    logger.info("=" * 60)
    
    try:
        # Initialize MLflow tracker
        logger.info("\nInitializing MLflow tracker...")
        tracker = MLflowTracker(config_path)
        
        # Initialize model trainer
        logger.info("Initializing model trainer...")
        trainer = ModelTrainer(config_path)
        
        # Track training
        logger.info("\nStarting tracked training...")
        model_path, metrics, run_id = track_training(trainer, tracker, run_name)
        
        logger.info("\n" + "=" * 60)
        logger.info("TRAINING PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("=" * 60)
        logger.info(f"\nModel saved to: {model_path}")
        logger.info(f"Final Accuracy: {metrics['val_accuracy']*100:.2f}%")
        logger.info(f"MLflow Run ID: {run_id}")
        logger.info(f"\nView results at: http://localhost:5000")
        
        return model_path, metrics, run_id
        
    except Exception as e:
        logger.error(f"Error during training: {e}")
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Train plant classification model with MLflow tracking')
    parser.add_argument(
        '--config',
        type=str,
        default='configs/config.yaml',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--run-name',
        type=str,
        default=None,
        help='Name for the MLflow run'
    )
    
    args = parser.parse_args()
    
    # Train model with tracking
    main(args.config, args.run_name)
