"""
API module for serving plant classification predictions
"""

from .app import app
from .model_handler import ModelHandler

__all__ = ['app', 'ModelHandler']
