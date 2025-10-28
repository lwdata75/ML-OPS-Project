"""
Model Training Module
Trains image classification model using FastAI
"""

import logging
import yaml
from pathlib import Path
import pandas as pd
import torch
from fastai.vision.all import *
from datetime import datetime
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ModelTrainer:
    """
    Train image classification model using FastAI
    """
    
    def __init__(self, config_path: str = 'configs/config.yaml'):
        """
        Initialize trainer with configuration
        
        Args:
            config_path: Path to configuration file
        """
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.model_config = self.config['model']
        self.data_config = self.config['data_processing']
        self.paths = self.config['paths']
        
        # Set device
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"Using device: {self.device}")
        
    def load_data(self):
        """
        Load train/val splits from CSV files
        
        Returns:
            DataLoaders object
        """
        logger.info("Loading data splits...")
        
        splits_dir = Path(self.paths['processed_data']).parent / 'splits'
        train_df = pd.read_csv(splits_dir / 'train.csv')
        val_df = pd.read_csv(splits_dir / 'val.csv')
        
        # Combine for FastAI DataBlock
        train_df['is_valid'] = False
        val_df['is_valid'] = True
        df = pd.concat([train_df, val_df], ignore_index=True)
        
        logger.info(f"Train samples: {len(train_df)}, Val samples: {len(val_df)}")
        logger.info(f"Label distribution:\n{df['label'].value_counts()}")
        
        # Create DataBlock with better augmentation
        dblock = DataBlock(
            blocks=(ImageBlock, CategoryBlock),
            get_x=ColReader('processed_path'),
            get_y=ColReader('label'),
            splitter=ColSplitter('is_valid'),
            item_tfms=RandomResizedCrop(self.data_config['image_size'][0], min_scale=0.5),
            batch_tfms=aug_transforms(
                mult=2.0,  # More aggressive augmentation
                do_flip=True,
                flip_vert=False,
                max_rotate=20.0,  # More rotation
                max_zoom=1.3,  # More zoom
                max_lighting=0.3,  # More lighting changes
                max_warp=0.3,  # More warping
                p_affine=0.8,
                p_lighting=0.8
            )
        )
        
        # Create DataLoaders
        dls = dblock.dataloaders(
            df,
            bs=self.data_config['batch_size'],
            num_workers=0  # Set to 0 for Windows compatibility
        )
        
        logger.info(f"Batch size: {self.data_config['batch_size']}")
        logger.info(f"Number of classes: {len(dls.vocab)}")
        logger.info(f"Classes: {dls.vocab}")
        
        return dls
    
    def create_learner(self, dls):
        """
        Create FastAI learner with pre-trained model
        
        Args:
            dls: DataLoaders object
            
        Returns:
            Learner object
        """
        logger.info(f"Creating learner with {self.model_config['architecture']}...")
        
        # Map architecture name to FastAI model
        arch_map = {
            'resnet18': resnet18,
            'resnet34': resnet34,
            'resnet50': resnet50,
            'efficientnet_b0': 'efficientnet_b0'
        }
        
        arch = arch_map.get(self.model_config['architecture'], resnet18)
        
        # Create learner
        learn = vision_learner(
            dls,
            arch,
            metrics=[accuracy, error_rate],
            pretrained=True
        )
        
        logger.info("Learner created successfully")
        return learn
    
    def find_learning_rate(self, learn):
        """
        Find optimal learning rate using LR finder
        
        Args:
            learn: Learner object
            
        Returns:
            Suggested learning rate
        """
        logger.info("Finding optimal learning rate...")
        lr_min, lr_steep = learn.lr_find()
        logger.info(f"LR Min: {lr_min:.2e}, LR Steep: {lr_steep:.2e}")
        return lr_steep
    
    def train(self, learn, lr=None):
        """
        Train the model
        
        Args:
            learn: Learner object
            lr: Learning rate (if None, uses config value)
            
        Returns:
            Training history
        """
        if lr is None:
            lr = self.model_config['learning_rate']
        
        epochs = self.model_config['epochs']
        
        logger.info(f"Starting training for {epochs} epochs with lr={lr:.2e}")
        logger.info("=" * 60)
        
        # Phase 1: Train head only with higher LR
        logger.info("Phase 1: Training head only - 8 epochs...")
        learn.freeze()
        learn.fit_one_cycle(8, lr_max=lr)
        
        # Save after phase 1
        best_acc = float(learn.recorder.values[-1][2])
        logger.info(f"Phase 1 complete. Best accuracy: {best_acc:.4f}")
        
        # Phase 2: Unfreeze and fine-tune with lower LR and early stopping
        logger.info("\nPhase 2: Fine-tuning all layers...")
        learn.unfreeze()
        
        # Track best model
        best_model_acc = best_acc
        patience = 5
        patience_counter = 0
        
        for epoch in range(epochs):
            learn.fit_one_cycle(1, lr_max=slice(lr/100, lr/10))
            current_acc = float(learn.recorder.values[-1][2])
            
            logger.info(f"Epoch {epoch+1}/{epochs} - Accuracy: {current_acc:.4f}")
            
            if current_acc > best_model_acc:
                best_model_acc = current_acc
                patience_counter = 0
                logger.info(f"  → New best accuracy: {best_model_acc:.4f}")
                # Save best model
                learn.export('models/best_model_temp.pkl')
            else:
                patience_counter += 1
                logger.info(f"  → No improvement (patience: {patience_counter}/{patience})")
            
            if patience_counter >= patience:
                logger.info(f"\nEarly stopping triggered after {epoch+1} epochs")
                logger.info(f"Best validation accuracy: {best_model_acc:.4f}")
                # Load best model
                try:
                    learn = load_learner('models/best_model_temp.pkl')
                except:
                    pass
                break
        
        logger.info("=" * 60)
        logger.info("Training completed!")
        
        return learn.recorder
    
    def evaluate(self, learn):
        """
        Evaluate model on validation set
        
        Args:
            learn: Learner object
            
        Returns:
            Dictionary with metrics
        """
        logger.info("Evaluating model...")
        
        # Get validation metrics
        val_loss, val_acc, val_error = learn.validate()
        
        metrics = {
            'val_loss': float(val_loss),
            'val_accuracy': float(val_acc),
            'val_error_rate': float(val_error)
        }
        
        logger.info("Validation Metrics:")
        logger.info(f"  Loss: {metrics['val_loss']:.4f}")
        logger.info(f"  Accuracy: {metrics['val_accuracy']:.4f} ({metrics['val_accuracy']*100:.2f}%)")
        logger.info(f"  Error Rate: {metrics['val_error_rate']:.4f} ({metrics['val_error_rate']*100:.2f}%)")
        
        return metrics
    
    def save_model(self, learn, metrics):
        """
        Save trained model and metadata
        
        Args:
            learn: Learner object
            metrics: Dictionary with evaluation metrics
        """
        models_dir = Path(self.paths['models'])
        models_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate model filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        model_name = f"plant_classifier_{timestamp}"
        
        # Save FastAI model
        model_path = models_dir / f"{model_name}.pkl"
        learn.export(model_path)
        logger.info(f"Model saved to: {model_path}")
        
        # Save model metadata
        metadata = {
            'model_name': model_name,
            'timestamp': timestamp,
            'architecture': self.model_config['architecture'],
            'input_size': self.data_config['image_size'],
            'num_classes': 2,
            'classes': ['dandelion', 'grass'],
            'metrics': metrics,
            'config': self.model_config
        }
        
        metadata_path = models_dir / f"{model_name}_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        logger.info(f"Metadata saved to: {metadata_path}")
        
        # Save as latest model
        latest_path = models_dir / "latest_model.pkl"
        learn.export(latest_path)
        logger.info(f"Latest model link saved to: {latest_path}")
        
        return model_path, metadata_path


def train_model(config_path: str = 'configs/config.yaml'):
    """
    Main training pipeline
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Tuple of (model_path, metrics)
    """
    logger.info("=" * 60)
    logger.info("STARTING MODEL TRAINING PIPELINE")
    logger.info("=" * 60)
    
    # Initialize trainer
    trainer = ModelTrainer(config_path)
    
    # Load data
    logger.info("\nStep 1: Loading data...")
    dls = trainer.load_data()
    
    # Show sample batch
    logger.info("\nDisplaying sample batch...")
    # dls.show_batch(max_n=4)  # Commented out for headless environment
    
    # Create learner
    logger.info("\nStep 2: Creating learner...")
    learn = trainer.create_learner(dls)
    
    # Find optimal learning rate (optional)
    # lr = trainer.find_learning_rate(learn)
    
    # Train model
    logger.info("\nStep 3: Training model...")
    recorder = trainer.train(learn)
    
    # Evaluate model
    logger.info("\nStep 4: Evaluating model...")
    metrics = trainer.evaluate(learn)
    
    # Save model
    logger.info("\nStep 5: Saving model...")
    model_path, metadata_path = trainer.save_model(learn, metrics)
    
    logger.info("\n" + "=" * 60)
    logger.info("TRAINING PIPELINE COMPLETED SUCCESSFULLY")
    logger.info("=" * 60)
    logger.info(f"\nModel saved to: {model_path}")
    logger.info(f"Final Accuracy: {metrics['val_accuracy']*100:.2f}%")
    
    return model_path, metrics


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train plant classification model')
    parser.add_argument(
        '--config',
        type=str,
        default='configs/config.yaml',
        help='Path to configuration file'
    )
    
    args = parser.parse_args()
    
    # Train model
    model_path, metrics = train_model(args.config)
