"""
S3/MinIO Storage Module
Upload and download models from S3-compatible storage
"""

import logging
import boto3
from botocore.exceptions import ClientError
from pathlib import Path
import yaml
from datetime import datetime
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class S3Storage:
    """
    S3/MinIO storage handler for models
    """
    
    def __init__(self, config_path: str = 'configs/config.yaml'):
        """
        Initialize S3 storage client
        
        Args:
            config_path: Path to configuration file
        """
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.s3_config = self.config['s3']
        
        # Initialize S3 client
        self.s3_client = boto3.client(
            's3',
            endpoint_url=self.s3_config['endpoint'],
            aws_access_key_id=self.s3_config['access_key'],
            aws_secret_access_key=self.s3_config['secret_key'],
            region_name=self.s3_config.get('region', 'us-east-1')
        )
        
        self.bucket_name = self.s3_config['bucket_name']
        
        logger.info(f"S3 client initialized for endpoint: {self.s3_config['endpoint']}")
        logger.info(f"Using bucket: {self.bucket_name}")
    
    def create_bucket_if_not_exists(self):
        """
        Create S3 bucket if it doesn't exist
        """
        try:
            # Check if bucket exists
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            logger.info(f"Bucket '{self.bucket_name}' already exists")
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                # Bucket doesn't exist, create it
                try:
                    self.s3_client.create_bucket(Bucket=self.bucket_name)
                    logger.info(f"Created bucket: {self.bucket_name}")
                except ClientError as create_error:
                    logger.error(f"Error creating bucket: {create_error}")
                    raise
            else:
                logger.error(f"Error checking bucket: {e}")
                raise
    
    def upload_file(self, file_path: str, s3_key: str, metadata: dict = None):
        """
        Upload file to S3
        
        Args:
            file_path: Local path to file
            s3_key: S3 object key (path in bucket)
            metadata: Optional metadata dict
            
        Returns:
            S3 URL of uploaded file
        """
        try:
            extra_args = {}
            if metadata:
                # Convert metadata values to strings
                extra_args['Metadata'] = {k: str(v) for k, v in metadata.items()}
            
            logger.info(f"Uploading {file_path} to s3://{self.bucket_name}/{s3_key}")
            
            self.s3_client.upload_file(
                file_path,
                self.bucket_name,
                s3_key,
                ExtraArgs=extra_args if extra_args else None
            )
            
            s3_url = f"s3://{self.bucket_name}/{s3_key}"
            logger.info(f"Successfully uploaded to {s3_url}")
            
            return s3_url
            
        except ClientError as e:
            logger.error(f"Error uploading file: {e}")
            raise
    
    def download_file(self, s3_key: str, local_path: str):
        """
        Download file from S3
        
        Args:
            s3_key: S3 object key
            local_path: Local path to save file
        """
        try:
            logger.info(f"Downloading s3://{self.bucket_name}/{s3_key} to {local_path}")
            
            self.s3_client.download_file(
                self.bucket_name,
                s3_key,
                local_path
            )
            
            logger.info(f"Successfully downloaded to {local_path}")
            
        except ClientError as e:
            logger.error(f"Error downloading file: {e}")
            raise
    
    def list_models(self, prefix: str = 'models/'):
        """
        List all models in S3 bucket
        
        Args:
            prefix: S3 key prefix to filter
            
        Returns:
            List of model objects
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            if 'Contents' not in response:
                logger.info(f"No objects found with prefix: {prefix}")
                return []
            
            models = []
            for obj in response['Contents']:
                models.append({
                    'key': obj['Key'],
                    'size': obj['Size'],
                    'last_modified': obj['LastModified'],
                    's3_url': f"s3://{self.bucket_name}/{obj['Key']}"
                })
            
            logger.info(f"Found {len(models)} objects with prefix: {prefix}")
            return models
            
        except ClientError as e:
            logger.error(f"Error listing objects: {e}")
            raise
    
    def delete_file(self, s3_key: str):
        """
        Delete file from S3
        
        Args:
            s3_key: S3 object key
        """
        try:
            logger.info(f"Deleting s3://{self.bucket_name}/{s3_key}")
            
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            logger.info(f"Successfully deleted {s3_key}")
            
        except ClientError as e:
            logger.error(f"Error deleting file: {e}")
            raise
    
    def get_file_metadata(self, s3_key: str):
        """
        Get metadata for S3 object
        
        Args:
            s3_key: S3 object key
            
        Returns:
            Metadata dict
        """
        try:
            response = self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            return {
                'size': response['ContentLength'],
                'last_modified': response['LastModified'],
                'metadata': response.get('Metadata', {})
            }
            
        except ClientError as e:
            logger.error(f"Error getting metadata: {e}")
            raise


def upload_model_to_s3(
    model_path: str,
    metadata_path: str = None,
    config_path: str = 'configs/config.yaml',
    version: str = None
):
    """
    Upload trained model to S3/MinIO
    
    Args:
        model_path: Path to model file
        metadata_path: Path to metadata JSON file
        config_path: Path to configuration file
        version: Optional version string (default: timestamp)
        
    Returns:
        Dictionary with S3 URLs
    """
    logger.info("=" * 60)
    logger.info("UPLOADING MODEL TO S3")
    logger.info("=" * 60)
    
    # Initialize storage
    storage = S3Storage(config_path)
    
    # Create bucket if needed
    logger.info("\nStep 1: Ensuring bucket exists...")
    storage.create_bucket_if_not_exists()
    
    # Prepare version
    if version is None:
        version = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    model_filename = Path(model_path).name
    
    # Upload model
    logger.info(f"\nStep 2: Uploading model file...")
    model_s3_key = f"models/{version}/{model_filename}"
    
    # Prepare metadata for S3
    s3_metadata = {
        'version': version,
        'upload_time': datetime.now().isoformat(),
        'model_type': 'fastai',
        'framework': 'pytorch'
    }
    
    model_s3_url = storage.upload_file(
        model_path,
        model_s3_key,
        metadata=s3_metadata
    )
    
    results = {
        'model_s3_url': model_s3_url,
        'model_s3_key': model_s3_key,
        'version': version
    }
    
    # Upload metadata if provided
    if metadata_path and Path(metadata_path).exists():
        logger.info(f"\nStep 3: Uploading metadata file...")
        metadata_s3_key = f"models/{version}/{Path(metadata_path).name}"
        metadata_s3_url = storage.upload_file(
            metadata_path,
            metadata_s3_key
        )
        results['metadata_s3_url'] = metadata_s3_url
        results['metadata_s3_key'] = metadata_s3_key
    
    # Upload as 'latest' version
    logger.info(f"\nStep 4: Uploading as 'latest' version...")
    latest_s3_key = f"models/latest/{model_filename}"
    latest_s3_url = storage.upload_file(
        model_path,
        latest_s3_key,
        metadata=s3_metadata
    )
    results['latest_s3_url'] = latest_s3_url
    results['latest_s3_key'] = latest_s3_key
    
    # Save upload info locally
    upload_info_path = Path('models') / f'upload_info_{version}.json'
    with open(upload_info_path, 'w') as f:
        json.dump(results, f, indent=2)
    logger.info(f"\nUpload info saved to: {upload_info_path}")
    
    logger.info("\n" + "=" * 60)
    logger.info("MODEL UPLOAD COMPLETE")
    logger.info("=" * 60)
    logger.info(f"\nModel S3 URL: {model_s3_url}")
    logger.info(f"Latest S3 URL: {latest_s3_url}")
    logger.info(f"Version: {version}")
    
    return results


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Upload model to S3/MinIO')
    parser.add_argument(
        '--model',
        type=str,
        required=True,
        help='Path to model file'
    )
    parser.add_argument(
        '--metadata',
        type=str,
        help='Path to metadata JSON file'
    )
    parser.add_argument(
        '--version',
        type=str,
        help='Model version (default: timestamp)'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='configs/config.yaml',
        help='Path to configuration file'
    )
    
    args = parser.parse_args()
    
    # Upload model
    results = upload_model_to_s3(
        args.model,
        args.metadata,
        args.config,
        args.version
    )
