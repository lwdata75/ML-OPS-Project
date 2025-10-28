"""
Main script to run model training
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from models.train import train_model

if __name__ == "__main__":
    # Run training
    model_path, metrics = train_model()
    
    print("\n" + "="*60)
    print("TRAINING COMPLETE!")
    print("="*60)
    print(f"\nModel: {model_path}")
    print(f"Validation Accuracy: {metrics['val_accuracy']*100:.2f}%")
    print(f"Validation Loss: {metrics['val_loss']:.4f}")
    print("\nReady for next steps (Objective 3: Model Evaluation)")
