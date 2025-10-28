"""
Storage module for S3/MinIO
"""

from .s3_storage import S3Storage, upload_model_to_s3

__all__ = ['S3Storage', 'upload_model_to_s3']
