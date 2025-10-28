"""
Data Preprocessing Module
Clean, validate, resize, and prepare images for training
"""

import os
import logging
from pathlib import Path
from typing import List, Tuple, Dict, Optional
import shutil
import pandas as pd
import numpy as np
from PIL import Image
import torch
from torchvision import transforms
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split
import json
from datetime import datetime
from tqdm import tqdm

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ImagePreprocessor:
    """
    Image preprocessing pipeline for cleaning and preparing images
    """
    
    def __init__(
        self,
        target_size: Tuple[int, int] = (224, 224),
        quality: int = 95,
        mode: str = 'RGB'
    ):
        """
        Initialize preprocessor
        
        Args:
            target_size: Target image size (height, width)
            quality: JPEG quality for saving (1-100)
            mode: Color mode ('RGB', 'L' for grayscale)
        """
        self.target_size = target_size
        self.quality = quality
        self.mode = mode
        
        self.stats = {
            'total': 0,
            'valid': 0,
            'invalid': 0,
            'corrupted': 0,
            'wrong_format': 0,
            'too_small': 0
        }
    
    def validate_image(
        self,
        image_path: str,
        min_size: Tuple[int, int] = (50, 50)
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate image file
        
        Args:
            image_path: Path to image
            min_size: Minimum acceptable size
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            with Image.open(image_path) as img:
                # Check if image is valid
                img.verify()
                
            # Reopen for further checks (verify() closes the file)
            with Image.open(image_path) as img:
                # Check size
                if img.size[0] < min_size[0] or img.size[1] < min_size[1]:
                    return False, f"Image too small: {img.size}"
                
                # Check mode
                if img.mode not in ['RGB', 'RGBA', 'L', 'P']:
                    return False, f"Unsupported mode: {img.mode}"
                
                return True, None
                
        except Exception as e:
            return False, str(e)
    
    def preprocess_image(
        self,
        image_path: str,
        output_path: str
    ) -> bool:
        """
        Preprocess a single image
        
        Args:
            image_path: Input image path
            output_path: Output image path
            
        Returns:
            bool: Success status
        """
        try:
            # Validate first
            is_valid, error = self.validate_image(image_path)
            if not is_valid:
                logger.debug(f"Invalid image {image_path}: {error}")
                self.stats['invalid'] += 1
                return False
            
            # Load and process image
            with Image.open(image_path) as img:
                # Convert to RGB if needed
                if img.mode != self.mode:
                    if img.mode == 'RGBA':
                        # Create white background for transparent images
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        background.paste(img, mask=img.split()[-1])
                        img = background
                    else:
                        img = img.convert(self.mode)
                
                # Resize
                img = img.resize(self.target_size, Image.Resampling.LANCZOS)
                
                # Save
                output_path = Path(output_path)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                img.save(output_path, 'JPEG', quality=self.quality, optimize=True)
            
            self.stats['valid'] += 1
            return True
            
        except Exception as e:
            logger.debug(f"Error preprocessing {image_path}: {e}")
            self.stats['corrupted'] += 1
            return False
    
    def preprocess_batch(
        self,
        input_paths: List[str],
        output_paths: List[str]
    ) -> List[bool]:
        """
        Preprocess a batch of images
        
        Args:
            input_paths: List of input image paths
            output_paths: List of output image paths
            
        Returns:
            List of success statuses
        """
        self.stats['total'] = len(input_paths)
        
        results = []
        for input_path, output_path in tqdm(
            zip(input_paths, output_paths),
            total=len(input_paths),
            desc="Preprocessing images"
        ):
            success = self.preprocess_image(input_path, output_path)
            results.append(success)
        
        return results
    
    def get_stats(self) -> Dict:
        """Get preprocessing statistics"""
        return {
            **self.stats,
            'valid_rate': (
                self.stats['valid'] / self.stats['total'] * 100
                if self.stats['total'] > 0 else 0
            )
        }


class PlantDataset(Dataset):
    """
    PyTorch Dataset for plant images
    """
    
    def __init__(
        self,
        df: pd.DataFrame,
        transform: Optional[transforms.Compose] = None
    ):
        """
        Initialize dataset
        
        Args:
            df: DataFrame with 'local_path' and 'label' columns
            transform: Torchvision transforms
        """
        self.df = df.copy()
        self.transform = transform
        
        # Encode labels
        self.label_to_idx = {'dandelion': 0, 'grass': 1}
        self.idx_to_label = {v: k for k, v in self.label_to_idx.items()}
    
    def __len__(self) -> int:
        return len(self.df)
    
    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        """Get image and label"""
        row = self.df.iloc[idx]
        
        # Load image
        image = Image.open(row['local_path']).convert('RGB')
        
        # Apply transforms
        if self.transform:
            image = self.transform(image)
        
        # Get label
        label = self.label_to_idx[row['label']]
        
        return image, label


def get_transforms(
    image_size: Tuple[int, int],
    augment: bool = False
) -> transforms.Compose:
    """
    Get image transforms for training/validation
    
    Args:
        image_size: Target image size
        augment: Whether to apply data augmentation
        
    Returns:
        Composed transforms
    """
    if augment:
        # Training transforms with augmentation
        return transforms.Compose([
            transforms.RandomResizedCrop(image_size[0]),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(15),
            transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    else:
        # Validation/test transforms (no augmentation)
        return transforms.Compose([
            transforms.Resize(image_size),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])


def create_data_splits(
    df: pd.DataFrame,
    train_split: float = 0.8,
    val_split: float = 0.1,
    test_split: float = 0.1,
    random_seed: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Split data into train, validation, and test sets
    
    Args:
        df: DataFrame with image data
        train_split: Training set ratio
        val_split: Validation set ratio
        test_split: Test set ratio
        random_seed: Random seed for reproducibility
        
    Returns:
        Tuple of (train_df, val_df, test_df)
    """
    assert abs(train_split + val_split + test_split - 1.0) < 1e-6, \
        "Splits must sum to 1.0"
    
    # First split: train vs (val + test)
    train_df, temp_df = train_test_split(
        df,
        train_size=train_split,
        random_state=random_seed,
        stratify=df['label']
    )
    
    # Second split: val vs test
    val_ratio = val_split / (val_split + test_split)
    val_df, test_df = train_test_split(
        temp_df,
        train_size=val_ratio,
        random_state=random_seed,
        stratify=temp_df['label']
    )
    
    logger.info(f"Data split - Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
    logger.info(f"Train label distribution:\n{train_df['label'].value_counts()}")
    logger.info(f"Val label distribution:\n{val_df['label'].value_counts()}")
    logger.info(f"Test label distribution:\n{test_df['label'].value_counts()}")
    
    return train_df, val_df, test_df


def preprocess_pipeline(
    metadata_csv: str,
    output_dir: str,
    config: Dict
) -> Dict[str, pd.DataFrame]:
    """
    Complete preprocessing pipeline
    
    Args:
        metadata_csv: Path to metadata CSV from extraction
        output_dir: Directory to save processed images
        config: Configuration dictionary
        
    Returns:
        Dictionary with train, val, test DataFrames
    """
    logger.info("Starting preprocessing pipeline")
    start_time = datetime.now()
    
    # Load metadata
    df = pd.read_csv(metadata_csv)
    df = df[df['status'] == 'success'].reset_index(drop=True)
    logger.info(f"Loaded {len(df)} successful downloads")
    
    # Initialize preprocessor
    preprocessor = ImagePreprocessor(
        target_size=tuple(config['data_processing']['image_size']),
        quality=95,
        mode='RGB'
    )
    
    # Create output paths
    output_dir = Path(output_dir)
    input_paths = df['local_path'].tolist()
    output_paths = [
        str(output_dir / Path(p).name) for p in input_paths
    ]
    
    # Preprocess images
    results = preprocessor.preprocess_batch(input_paths, output_paths)
    
    # Update DataFrame with results
    df['processed_path'] = output_paths
    df['preprocessing_success'] = results
    df = df[df['preprocessing_success']].reset_index(drop=True)
    
    # Log statistics
    stats = preprocessor.get_stats()
    logger.info("=" * 50)
    logger.info("Preprocessing Statistics:")
    logger.info(f"  Total images: {stats['total']}")
    logger.info(f"  Valid: {stats['valid']}")
    logger.info(f"  Invalid: {stats['invalid']}")
    logger.info(f"  Corrupted: {stats['corrupted']}")
    logger.info(f"  Valid Rate: {stats['valid_rate']:.2f}%")
    logger.info("=" * 50)
    
    # Create data splits
    train_df, val_df, test_df = create_data_splits(
        df,
        train_split=config['data_processing']['train_split'],
        val_split=config['data_processing']['val_split'],
        test_split=config['data_processing']['test_split'],
        random_seed=config['data_processing']['random_seed']
    )
    
    # Save splits
    splits_dir = output_dir.parent / 'splits'
    splits_dir.mkdir(exist_ok=True)
    
    train_df.to_csv(splits_dir / 'train.csv', index=False)
    val_df.to_csv(splits_dir / 'val.csv', index=False)
    test_df.to_csv(splits_dir / 'test.csv', index=False)
    
    # Save metadata
    metadata = {
        'creation_date': datetime.now().isoformat(),
        'total_images': len(df),
        'train_size': len(train_df),
        'val_size': len(val_df),
        'test_size': len(test_df),
        'image_size': config['data_processing']['image_size'],
        'preprocessing_stats': stats,
        'label_distribution': df['label'].value_counts().to_dict()
    }
    
    with open(splits_dir / 'metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
    
    duration = (datetime.now() - start_time).total_seconds()
    logger.info(f"Preprocessing completed in {duration:.2f} seconds")
    
    return {
        'train': train_df,
        'val': val_df,
        'test': test_df
    }


if __name__ == "__main__":
    import yaml
    
    # Load config
    with open('configs/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Run preprocessing
    splits = preprocess_pipeline(
        metadata_csv=f"{config['paths']['raw_data']}/download_metadata.csv",
        output_dir=config['paths']['processed_data'],
        config=config
    )
    
    logger.info("Preprocessing pipeline completed successfully")


def validate_images() -> Dict:
    """
    Validate image quality and correctness for Airflow pipeline.
    
    Returns:
        Dictionary with validation results
    """
    try:
        import yaml
        with open('configs/config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        raw_dir = Path(config['paths']['raw_data'])
        image_files = list(raw_dir.glob('**/*.jpg')) + list(raw_dir.glob('**/*.png'))
        
        valid_count = 0
        invalid_count = 0
        
        for img_path in image_files:
            try:
                with Image.open(img_path) as img:
                    img.verify()
                    valid_count += 1
            except Exception:
                invalid_count += 1
        
        total = len(image_files)
        valid_ratio = valid_count / total if total > 0 else 0
        
        results = {
            'total_images': total,
            'valid_images': valid_count,
            'invalid_images': invalid_count,
            'valid_ratio': valid_ratio
        }
        
        logger.info(f"Validation: {valid_count}/{total} valid images ({valid_ratio:.2%})")
        return results
        
    except Exception as e:
        logger.error(f"Error validating images: {e}")
        raise


def preprocess_all_images() -> int:
    """
    Preprocess all images for Airflow pipeline.
    
    Returns:
        Number of successfully preprocessed images
    """
    try:
        import yaml
        with open('configs/config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        # Run preprocessing pipeline
        splits = preprocess_pipeline(
            metadata_csv=f"{config['paths']['raw_data']}/download_metadata.csv",
            output_dir=config['paths']['processed_data'],
            config=config
        )
        
        total_processed = len(splits['train']) + len(splits['val']) + len(splits['test'])
        logger.info(f"Preprocessed {total_processed} images successfully")
        
        return total_processed
        
    except Exception as e:
        logger.error(f"Error preprocessing images: {e}")
        raise
