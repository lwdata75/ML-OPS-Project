"""
Main script for data extraction and preprocessing pipeline (Objective 1)
"""

import os
import sys
import yaml
import logging
import argparse
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent))

from src.data.extract import extract_images_from_csv
from src.data.preprocess import preprocess_pipeline
from src.data.database import initialize_database

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main(config_path: str = 'configs/config.yaml'):
    """
    Main pipeline for data extraction and preprocessing
    
    Args:
        config_path: Path to configuration file
    """
    logger.info("=" * 60)
    logger.info("STARTING DATA EXTRACTION AND PREPROCESSING PIPELINE")
    logger.info("=" * 60)
    
    # Load configuration
    logger.info(f"Loading configuration from {config_path}")
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Create necessary directories
    for path_key, path_value in config['paths'].items():
        if path_key not in ['csv_dandelion', 'csv_grass']:
            Path(path_value).mkdir(parents=True, exist_ok=True)
    
    # Step 1: Extract images from CSV
    logger.info("\n" + "=" * 60)
    logger.info("STEP 1: EXTRACTING IMAGES FROM CSV FILES")
    logger.info("=" * 60)
    
    metadata_df = extract_images_from_csv(
        dandelion_csv=config['paths']['csv_dandelion'],
        grass_csv=config['paths']['csv_grass'],
        output_dir=config['paths']['raw_data'],
        max_retries=config['data_processing']['max_download_retries'],
        timeout=config['data_processing']['download_timeout']
    )
    
    # Save extraction metadata
    metadata_csv = Path(config['paths']['raw_data']) / 'download_metadata.csv'
    metadata_df.to_csv(metadata_csv, index=False)
    logger.info(f"Extraction metadata saved to {metadata_csv}")
    
    # Step 2: Preprocess images
    logger.info("\n" + "=" * 60)
    logger.info("STEP 2: PREPROCESSING IMAGES")
    logger.info("=" * 60)
    
    splits = preprocess_pipeline(
        metadata_csv=str(metadata_csv),
        output_dir=config['paths']['processed_data'],
        config=config
    )
    
    # Step 3: Initialize database
    logger.info("\n" + "=" * 60)
    logger.info("STEP 3: INITIALIZING DATABASE")
    logger.info("=" * 60)
    
    try:
        # Use all successful records for database
        all_data = metadata_df[metadata_df['status'] == 'success'].copy()
        
        db_manager = initialize_database(config['database'], all_data)
        
        logger.info("Database initialized successfully")
        
        # Print final statistics
        stats = db_manager.get_stats()
        logger.info("\nFinal Database Statistics:")
        logger.info(f"  Total records: {stats['total_records']}")
        logger.info(f"  Dandelions: {stats['by_label'].get('dandelion', 0)}")
        logger.info(f"  Grass: {stats['by_label'].get('grass', 0)}")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        logger.info("Continuing without database (data saved to CSV files)")
    
    # Final summary
    logger.info("\n" + "=" * 60)
    logger.info("PIPELINE COMPLETED SUCCESSFULLY")
    logger.info("=" * 60)
    logger.info(f"\nData locations:")
    logger.info(f"  Raw images: {config['paths']['raw_data']}")
    logger.info(f"  Processed images: {config['paths']['processed_data']}")
    logger.info(f"  Train/Val/Test splits: {config['paths']['processed_data']}/../splits/")
    logger.info(f"  Metadata: {metadata_csv}")
    
    logger.info(f"\nDataset sizes:")
    logger.info(f"  Training: {len(splits['train'])} images")
    logger.info(f"  Validation: {len(splits['val'])} images")
    logger.info(f"  Test: {len(splits['test'])} images")
    logger.info(f"  Total: {len(splits['train']) + len(splits['val']) + len(splits['test'])} images")
    
    logger.info("\n✓ Data extraction and preprocessing completed!")
    logger.info("✓ Ready for model training (Objective 2)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Plant Classification - Data Extraction and Preprocessing"
    )
    parser.add_argument(
        '--config',
        type=str,
        default='configs/config.yaml',
        help='Path to configuration file'
    )
    
    args = parser.parse_args()
    
    main(args.config)
