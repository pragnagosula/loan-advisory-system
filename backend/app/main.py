# backend/app/main.py - FINAL FIX

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Loan Eligibility API",
    description="AI-powered loan eligibility with MongoDB and bank statement analysis",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create necessary directories
os.makedirs("temp", exist_ok=True)
os.makedirs("models", exist_ok=True)
os.makedirs("logs", exist_ok=True)

logger.info("Directories created/verified")

# Import routers - DO NOT use "from app.routers import" syntax
# Use direct import to preserve prefixes

import app.routers.auth as auth_router
import app.routers.upload as upload_router
import app.routers.predict as predict_router

# Include routers with their prefixes
app.include_router(auth_router.router)
app.include_router(upload_router.router)
app.include_router(predict_router.router)

logger.info("All routers included")

@app.get("/")
def read_root():
    return {
        "message": "Loan Eligibility API", 
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "routers": {
            "auth": "loaded",
            "upload": "loaded",
            "predict": "loaded"
        }
    }

# List all routes on startup
@app.on_event("startup")
async def startup_event():
    logger.info("=" * 50)
    logger.info("Application Starting...")
    logger.info("=" * 50)
    logger.info("Available routes:")
    for route in app.routes:
        if hasattr(route, 'methods') and hasattr(route, 'path'):
            methods = ', '.join(route.methods)
            logger.info(f"  {methods:10s} {route.path}")
    logger.info("=" * 50)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)