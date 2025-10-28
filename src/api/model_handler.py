"""
Model Handler for loading and serving predictions
"""

import logging
import os
from pathlib import Path
from typing import Dict, Any, Optional
import torch
from fastai.vision.all import load_learner, PILImage
from PIL import Image
import io
import json
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelHandler:
    """
    Handle model loading and predictions
    """
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize the model handler
        
        Args:
            model_path: Path to the model file (optional, uses latest if None)
        """
        self.model = None
        # Allow overriding the model path via env variable for container deployments
        self.model_path = model_path or os.getenv("MODEL_PATH", "models/plant_classifier_final.pkl")
        self.model_info = {}
        self.load_model()
        
    def load_model(self):
        """Load the FastAI model"""
        try:
            model_path = Path(self.model_path)
            
            if not model_path.exists():
                raise FileNotFoundError(f"Model not found: {model_path}")
            
            logger.info(f"Loading model from: {model_path}")
            start_time = time.time()
            
            # Load FastAI learner with CPU device to avoid CUDA issues
            import fastai.vision.all as fv
            
            # Set default device to CPU
            fv.defaults.device = torch.device('cpu')
            
            # Load model
            self.model = load_learner(model_path, cpu=True)
            
            load_time = time.time() - start_time
            logger.info(f"Model loaded successfully in {load_time:.2f}s")
            
            # Load metadata if available
            metadata_path = model_path.parent / f"{model_path.stem}_metadata.json"
            if metadata_path.exists():
                with open(metadata_path, 'r') as f:
                    self.model_info = json.load(f)
                logger.info("Model metadata loaded")
            
            # Get model info
            self.model_info['vocab'] = self.model.dls.vocab
            self.model_info['classes'] = list(self.model.dls.vocab)
            self.model_info['num_classes'] = len(self.model.dls.vocab)
            self.model_info['model_path'] = str(model_path)
            self.model_info['load_time'] = load_time
            
            logger.info(f"Model ready. Classes: {self.model_info['classes']}")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def predict(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Make prediction on image bytes
        
        Args:
            image_bytes: Image as bytes
            
        Returns:
            Dictionary with prediction results
        """
        try:
            start_time = time.time()
            
            logger.info(f"Starting prediction. Image size: {len(image_bytes)} bytes")
            
            # Convert bytes to PIL Image first
            pil_image = Image.open(io.BytesIO(image_bytes))
            logger.info(f"Image loaded: {pil_image.size}, mode: {pil_image.mode}, format: {pil_image.format}")
            
            # Convert RGBA to RGB if needed
            if pil_image.mode == 'RGBA':
                pil_image = pil_image.convert('RGB')
                logger.info("Converted RGBA to RGB")
            
            # Convert to FastAI PILImage
            # Save to bytes buffer to avoid path issues
            img_buffer = io.BytesIO()
            pil_image.save(img_buffer, format='JPEG')
            img_buffer.seek(0)
            
            # Create PILImage from bytes
            fastai_image = PILImage.create(img_buffer)
            
            # Make prediction using FastAI
            logger.info("Calling model.predict()...")
            pred_class, pred_idx, probs = self.model.predict(fastai_image)
            logger.info(f"Prediction complete: {pred_class}")
            
            # Get prediction time
            pred_time = time.time() - start_time
            
            # Prepare results
            results = {
                'prediction': str(pred_class),
                'confidence': float(probs[pred_idx]),
                'probabilities': {
                    str(class_name): float(prob) 
                    for class_name, prob in zip(self.model.dls.vocab, probs)
                },
                'prediction_time_ms': round(pred_time * 1000, 2),
                'all_predictions': [
                    {
                        'class': str(class_name),
                        'confidence': float(prob)
                    }
                    for class_name, prob in sorted(
                        zip(self.model.dls.vocab, probs),
                        key=lambda x: x[1],
                        reverse=True
                    )
                ]
            }
            
            logger.info(f"Prediction: {pred_class} ({probs[pred_idx]:.2%}) in {pred_time*1000:.2f}ms")
            
            return results
            
        except Exception as e:
            logger.error(f"Prediction error: {type(e).__name__}: {str(e)}", exc_info=True)
            raise
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        return {
            'status': 'ready' if self.model is not None else 'not_loaded',
            'model_path': self.model_info.get('model_path'),
            'classes': self.model_info.get('classes', []),
            'num_classes': self.model_info.get('num_classes', 0),
            'architecture': self.model_info.get('architecture', 'unknown'),
            'metadata': {
                k: v for k, v in self.model_info.items() 
                if k not in ['vocab', 'config']
            }
        }
    
    def reload_model(self, model_path: Optional[str] = None):
        """
        Reload the model
        
        Args:
            model_path: New model path (optional)
        """
        if model_path:
            self.model_path = model_path
        
        logger.info("Reloading model...")
        self.load_model()
        logger.info("Model reloaded successfully")
