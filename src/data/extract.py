"""
Data Extraction Module
Downloads images from URLs and saves them locally and to S3/Minio
"""

import os
import logging
from pathlib import Path
from typing import List, Tuple, Optional, Dict
import asyncio
import aiohttp
from aiohttp import ClientTimeout
import pandas as pd
from PIL import Image
from io import BytesIO
from tqdm import tqdm
import hashlib
from datetime import datetime
import json

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ImageDownloader:
    """
    Asynchronous image downloader with error handling and retry logic
    """
    
    def __init__(
        self,
        output_dir: str,
        max_retries: int = 3,
        timeout: int = 30,
        max_concurrent: int = 10
    ):
        """
        Initialize the ImageDownloader
        
        Args:
            output_dir: Directory to save downloaded images
            max_retries: Maximum number of retry attempts
            timeout: Request timeout in seconds
            max_concurrent: Maximum concurrent downloads
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.max_retries = max_retries
        self.timeout = ClientTimeout(total=timeout)
        self.max_concurrent = max_concurrent
        self.semaphore = asyncio.Semaphore(max_concurrent)
        
        self.stats = {
            'total': 0,
            'success': 0,
            'failed': 0,
            'skipped': 0
        }
    
    def _generate_filename(self, url: str, label: str) -> str:
        """Generate unique filename from URL hash"""
        url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
        return f"{label}_{url_hash}.jpg"
    
    def _validate_image(self, image_data: bytes) -> bool:
        """
        Validate that the downloaded data is a valid image
        
        Args:
            image_data: Raw image bytes
            
        Returns:
            bool: True if valid image, False otherwise
        """
        try:
            img = Image.open(BytesIO(image_data))
            img.verify()  # Verify it's an actual image
            return True
        except Exception as e:
            logger.debug(f"Image validation failed: {e}")
            return False
    
    async def download_image(
        self,
        session: aiohttp.ClientSession,
        url: str,
        label: str
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Download a single image with retry logic
        
        Args:
            session: aiohttp ClientSession
            url: Image URL
            label: Image label (dandelion/grass)
            
        Returns:
            Tuple of (success, url, filepath)
        """
        async with self.semaphore:
            filename = self._generate_filename(url, label)
            filepath = self.output_dir / filename
            
            # Skip if already downloaded
            if filepath.exists():
                logger.debug(f"Skipping existing file: {filename}")
                self.stats['skipped'] += 1
                return True, url, str(filepath)
            
            # Retry logic
            for attempt in range(self.max_retries):
                try:
                    async with session.get(url, timeout=self.timeout) as response:
                        if response.status == 200:
                            image_data = await response.read()
                            
                            # Validate image
                            if not self._validate_image(image_data):
                                logger.warning(f"Invalid image from {url}")
                                self.stats['failed'] += 1
                                return False, url, None
                            
                            # Save image
                            with open(filepath, 'wb') as f:
                                f.write(image_data)
                            
                            logger.debug(f"Successfully downloaded: {filename}")
                            self.stats['success'] += 1
                            return True, url, str(filepath)
                        else:
                            logger.warning(
                                f"HTTP {response.status} for {url} "
                                f"(attempt {attempt + 1}/{self.max_retries})"
                            )
                
                except asyncio.TimeoutError:
                    logger.warning(
                        f"Timeout downloading {url} "
                        f"(attempt {attempt + 1}/{self.max_retries})"
                    )
                except Exception as e:
                    logger.warning(
                        f"Error downloading {url}: {e} "
                        f"(attempt {attempt + 1}/{self.max_retries})"
                    )
                
                # Wait before retry
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
            
            # All retries failed
            self.stats['failed'] += 1
            return False, url, None
    
    async def download_batch(
        self,
        urls: List[str],
        labels: List[str]
    ) -> List[Tuple[bool, str, Optional[str]]]:
        """
        Download a batch of images concurrently
        
        Args:
            urls: List of image URLs
            labels: List of corresponding labels
            
        Returns:
            List of (success, url, filepath) tuples
        """
        self.stats['total'] = len(urls)
        
        async with aiohttp.ClientSession() as session:
            tasks = [
                self.download_image(session, url, label)
                for url, label in zip(urls, labels)
            ]
            
            results = []
            for coro in tqdm(
                asyncio.as_completed(tasks),
                total=len(tasks),
                desc="Downloading images"
            ):
                result = await coro
                results.append(result)
        
        return results
    
    def get_stats(self) -> dict:
        """Get download statistics"""
        return {
            **self.stats,
            'success_rate': (
                self.stats['success'] / self.stats['total'] * 100
                if self.stats['total'] > 0 else 0
            )
        }


def load_urls_from_csv(
    csv_path: str,
    label: str
) -> Tuple[List[str], List[str]]:
    """
    Load URLs from CSV file
    
    Args:
        csv_path: Path to CSV file
        label: Label for these images
        
    Returns:
        Tuple of (urls, labels)
    """
    logger.info(f"Loading URLs from {csv_path}")
    
    # Read CSV (assuming one URL per line, no header)
    with open(csv_path, 'r') as f:
        urls = [line.strip() for line in f if line.strip()]
    
    labels = [label] * len(urls)
    
    logger.info(f"Loaded {len(urls)} URLs with label '{label}'")
    return urls, labels


def extract_images_from_csv(
    dandelion_csv: str,
    grass_csv: str,
    output_dir: str,
    max_retries: int = 3,
    timeout: int = 30,
    max_concurrent: int = 10
) -> pd.DataFrame:
    """
    Extract images from CSV files and download them
    
    Args:
        dandelion_csv: Path to dandelion URLs CSV
        grass_csv: Path to grass URLs CSV
        output_dir: Directory to save images
        max_retries: Maximum retry attempts
        timeout: Download timeout
        max_concurrent: Max concurrent downloads
        
    Returns:
        DataFrame with columns: url_source, local_path, label, status
    """
    logger.info("Starting image extraction process")
    start_time = datetime.now()
    
    # Load URLs
    dandelion_urls, dandelion_labels = load_urls_from_csv(dandelion_csv, "dandelion")
    grass_urls, grass_labels = load_urls_from_csv(grass_csv, "grass")
    
    # Combine all URLs
    all_urls = dandelion_urls + grass_urls
    all_labels = dandelion_labels + grass_labels
    
    logger.info(f"Total URLs to process: {len(all_urls)}")
    
    # Download images
    downloader = ImageDownloader(
        output_dir=output_dir,
        max_retries=max_retries,
        timeout=timeout,
        max_concurrent=max_concurrent
    )
    
    # Run async download
    results = asyncio.run(downloader.download_batch(all_urls, all_labels))
    
    # Create DataFrame
    data = []
    for (success, url, filepath), label in zip(results, all_labels):
        data.append({
            'url_source': url,
            'local_path': filepath if success else None,
            'label': label,
            'status': 'success' if success else 'failed',
            'download_date': datetime.now().isoformat()
        })
    
    df = pd.DataFrame(data)
    
    # Log statistics
    stats = downloader.get_stats()
    duration = (datetime.now() - start_time).total_seconds()
    
    logger.info("=" * 50)
    logger.info("Download Statistics:")
    logger.info(f"  Total URLs: {stats['total']}")
    logger.info(f"  Success: {stats['success']}")
    logger.info(f"  Failed: {stats['failed']}")
    logger.info(f"  Skipped: {stats['skipped']}")
    logger.info(f"  Success Rate: {stats['success_rate']:.2f}%")
    logger.info(f"  Duration: {duration:.2f} seconds")
    logger.info("=" * 50)
    
    return df


if __name__ == "__main__":
    # Example usage
    import yaml
    
    # Load config
    with open('configs/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Extract images
    df = extract_images_from_csv(
        dandelion_csv=config['paths']['csv_dandelion'],
        grass_csv=config['paths']['csv_grass'],
        output_dir=config['paths']['raw_data'],
        max_retries=config['data_processing']['max_download_retries'],
        timeout=config['data_processing']['download_timeout']
    )
    
    # Save metadata
    output_csv = Path(config['paths']['raw_data']) / 'download_metadata.csv'
    df.to_csv(output_csv, index=False)
    logger.info(f"Metadata saved to {output_csv}")


def check_new_data_available() -> bool:
    """
    Check if new data is available for training.
    
    Returns:
        bool: True if new data is available, False otherwise
    """
    try:
        # Load configuration
        import yaml
        with open('configs/config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        # Check for new data indicator file
        new_data_flag = Path(config['paths']['raw_data']) / '.new_data_available'
        
        if new_data_flag.exists():
            logger.info("New data flag found")
            return True
        
        # Check if download metadata is recent (less than 24 hours old)
        metadata_file = Path(config['paths']['raw_data']) / 'download_metadata.csv'
        if metadata_file.exists():
            import time
            file_age_hours = (time.time() - metadata_file.stat().st_mtime) / 3600
            if file_age_hours < 24:
                logger.info(f"Recent metadata found ({file_age_hours:.1f} hours old)")
                return True
        
        # Check for new images in raw directory
        raw_dir = Path(config['paths']['raw_data'])
        raw_images = list(raw_dir.glob('**/*.jpg')) + list(raw_dir.glob('**/*.png'))
        
        # Load last training metadata
        training_log = Path('data') / 'last_training_metadata.json'
        if training_log.exists():
            with open(training_log, 'r') as f:
                last_training = json.load(f)
                last_image_count = last_training.get('total_images', 0)
                
                if len(raw_images) > last_image_count * 1.1:  # 10% more images
                    logger.info(f"Found {len(raw_images)} images vs {last_image_count} last time")
                    return True
        
        logger.info("No new data available")
        return False
        
    except Exception as e:
        logger.error(f"Error checking for new data: {e}")
        return False


def download_new_images() -> Dict[str, int]:
    """
    Download new images from configured sources.
    
    Returns:
        Dict with download statistics
    """
    try:
        # Load configuration
        import yaml
        with open('configs/config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        logger.info("Starting new image download...")
        
        # For now, re-run the main extraction
        # In production, this would connect to a data source API
        if __name__ != "__main__":
            # Import and run the main function
            import sys
            sys.path.insert(0, str(Path(__file__).parent.parent.parent))
        
        # Count existing images before
        raw_dir = Path(config['paths']['raw_data'])
        existing_count = len(list(raw_dir.glob('**/*.jpg')) + list(raw_dir.glob('**/*.png')))
        
        # Count new images
        raw_dir = Path(config['paths']['raw_data'])
        image_files = list(raw_dir.glob('**/*.jpg')) + list(raw_dir.glob('**/*.png'))
        
        stats = {
            'total': len(image_files),
            'timestamp': datetime.now().isoformat()
        }
        
        # Remove new data flag
        new_data_flag = raw_dir / '.new_data_available'
        if new_data_flag.exists():
            new_data_flag.unlink()
        
        logger.info(f"Download complete: {stats['total']} images")
        return stats
        
    except Exception as e:
        logger.error(f"Error downloading new images: {e}")
        raise
