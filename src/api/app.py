"""
FastAPI application for plant classification
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, status
from fastapi.responses import JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import logging
import os
from datetime import datetime
import time

# Prometheus metrics
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from prometheus_client import CollectorRegistry

from .model_handler import ModelHandler

# Configure logging
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, log_level, logging.INFO),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Prometheus metrics
registry = CollectorRegistry()

# Request metrics
api_requests_total = Counter(
    'api_requests_total',
    'Total API requests',
    ['method', 'endpoint', 'status'],
    registry=registry
)

api_request_duration = Histogram(
    'api_request_duration_seconds',
    'API request duration',
    ['method', 'endpoint'],
    registry=registry,
    buckets=(0.01, 0.05, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0)
)

# Model metrics
model_inference_duration = Histogram(
    'model_inference_duration_seconds',
    'Model inference duration',
    registry=registry,
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0)
)

model_predictions_total = Counter(
    'model_predictions_total',
    'Total model predictions',
    ['predicted_class', 'confidence_level'],
    registry=registry
)

model_accuracy_gauge = Gauge(
    'model_accuracy',
    'Current model accuracy',
    registry=registry
)

model_loaded_gauge = Gauge(
    'model_loaded',
    'Model loaded status (1=loaded, 0=not loaded)',
    registry=registry
)

# Error metrics
api_errors_total = Counter(
    'api_errors_total',
    'Total API errors',
    ['error_type'],
    registry=registry
)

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


# Middleware for request tracking
@app.middleware("http")
async def track_requests(request, call_next):
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    
    # Record metrics
    api_requests_total.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    
    api_request_duration.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)
    
    return response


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
        
        # Make prediction with timing
        start_time = time.time()
        result = model_handler.predict(image_bytes)
        inference_time = time.time() - start_time
        
        # Record metrics
        model_inference_duration.observe(inference_time)
        
        # Determine confidence level
        confidence = result['confidence']
        if confidence >= 0.9:
            confidence_level = 'high'
        elif confidence >= 0.7:
            confidence_level = 'medium'
        else:
            confidence_level = 'low'
        
        model_predictions_total.labels(
            predicted_class=result['prediction'],
            confidence_level=confidence_level
        ).inc()
        
        return result
        
    except Exception as e:
        # Record error
        api_errors_total.labels(error_type=type(e).__name__).inc()
        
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


@app.get("/metrics", tags=["Monitoring"])
async def metrics():
    """
    Prometheus metrics endpoint
    
    Returns:
        Prometheus-formatted metrics
    """
    # Update model status gauge
    if model_handler and model_handler.model:
        model_loaded_gauge.set(1)
        # Update model accuracy if available
        if 'accuracy' in model_handler.model_info.get('metadata', {}):
            model_accuracy_gauge.set(model_handler.model_info['metadata']['accuracy'])
    else:
        model_loaded_gauge.set(0)
    
    # Generate Prometheus metrics
    return Response(
        content=generate_latest(registry),
        media_type=CONTENT_TYPE_LATEST
    )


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
