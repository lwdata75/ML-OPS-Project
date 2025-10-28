"""
FastAPI application for plant classification
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import logging
import os
from datetime import datetime
import time

from .model_handler import ModelHandler

# Configure logging
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, log_level, logging.INFO),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Plant Classification API",
    description="API for classifying plant images (Dandelion vs Grass)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model handler
model_handler: Optional[ModelHandler] = None


# Response models
class HealthResponse(BaseModel):
    status: str
    timestamp: str
    model_loaded: bool
    uptime_seconds: float


class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    probabilities: Dict[str, float]
    prediction_time_ms: float
    all_predictions: List[Dict[str, Any]]


class ModelInfoResponse(BaseModel):
    status: str
    model_path: Optional[str]
    classes: List[str]
    num_classes: int
    architecture: str
    metadata: Dict[str, Any]


# Startup time
startup_time = time.time()


@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    global model_handler
    try:
        logger.info("Starting Plant Classification API...")
        logger.info("Loading model...")
        model_handler = ModelHandler()
        logger.info("API ready!")
    except Exception as e:
        logger.error(f"Failed to load model on startup: {e}")
        logger.warning("API started without model. Use /reload endpoint to load model.")


@app.get("/", tags=["General"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Plant Classification API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "predict": "POST /predict - Upload image for prediction",
            "model_info": "GET /model/info - Get model information",
            "health": "GET /health - Check API health"
        }
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy" if model_handler and model_handler.model else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "model_loaded": model_handler is not None and model_handler.model is not None,
        "uptime_seconds": time.time() - startup_time
    }


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict(file: UploadFile = File(...)):
    """
    Predict plant class from uploaded image
    
    Args:
        file: Image file (JPEG, PNG)
        
    Returns:
        Prediction results with confidence scores
    """
    # Check if model is loaded
    if model_handler is None or model_handler.model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded. Please wait or contact administrator."
        )
    
    # Validate file type
    allowed_types = ["image/jpeg", "image/jpg", "image/png"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed types: {', '.join(allowed_types)}"
        )
    
    try:
        # Read image bytes
        image_bytes = await file.read()
        logger.info(f"Received file: {file.filename}, size: {len(image_bytes)} bytes")
        
        # Make prediction
        result = model_handler.predict(image_bytes)
        
        return result
        
    except Exception as e:
        error_msg = f"{type(e).__name__}: {str(e)}" if str(e) else f"{type(e).__name__} (no message)"
        logger.error(f"Prediction error: {error_msg}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {error_msg}"
        )


@app.post("/predict/batch", tags=["Prediction"])
async def predict_batch(files: List[UploadFile] = File(...)):
    """
    Predict plant class for multiple images
    
    Args:
        files: List of image files
        
    Returns:
        List of prediction results
    """
    if model_handler is None or model_handler.model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded"
        )
    
    if len(files) > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum 10 images allowed per batch"
        )
    
    results = []
    
    for idx, file in enumerate(files):
        try:
            image_bytes = await file.read()
            result = model_handler.predict(image_bytes)
            results.append({
                "filename": file.filename,
                "index": idx,
                "success": True,
                "result": result
            })
        except Exception as e:
            logger.error(f"Error predicting {file.filename}: {e}")
            results.append({
                "filename": file.filename,
                "index": idx,
                "success": False,
                "error": str(e)
            })
    
    return {
        "total": len(files),
        "successful": sum(1 for r in results if r["success"]),
        "failed": sum(1 for r in results if not r["success"]),
        "results": results
    }


@app.get("/model/info", response_model=ModelInfoResponse, tags=["Model"])
async def get_model_info():
    """Get information about the loaded model"""
    if model_handler is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded"
        )
    
    return model_handler.get_model_info()


@app.post("/model/reload", tags=["Model"])
async def reload_model(model_path: Optional[str] = None):
    """
    Reload the model (admin endpoint)
    
    Args:
        model_path: Path to new model file (optional)
    """
    global model_handler
    
    try:
        if model_handler is None:
            model_handler = ModelHandler(model_path)
        else:
            model_handler.reload_model(model_path)
        
        return {
            "status": "success",
            "message": "Model reloaded successfully",
            "model_info": model_handler.get_model_info()
        }
    except Exception as e:
        logger.error(f"Model reload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Model reload failed: {str(e)}"
        )


@app.get("/model/classes", tags=["Model"])
async def get_classes():
    """Get list of classes the model can predict"""
    if model_handler is None or model_handler.model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded"
        )
    
    return {
        "classes": model_handler.model_info.get('classes', []),
        "num_classes": model_handler.model_info.get('num_classes', 0)
    }


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "timestamp": datetime.utcnow().isoformat()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "status_code": 500,
            "timestamp": datetime.utcnow().isoformat()
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
