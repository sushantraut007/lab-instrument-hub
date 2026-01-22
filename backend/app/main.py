"""
FastAPI Application
===================

Lab Instrument Integration Hub - Main Application
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import init_db
from .api import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    print(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    init_db()
    yield
    print("Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    ## Lab Instrument Integration Hub
    
    A unified platform for integrating and monitoring laboratory instruments.
    
    ### Features
    - Real-time instrument monitoring
    - Data collection and storage
    - Threshold-based alerting
    - WebSocket live data streaming
    - Multi-format data parsing
    
    ### Supported Instruments
    - Ultra-low freezers (-80°C)
    - PCR thermal cyclers
    - Analytical balances
    - pH meters
    - Spectrophotometers
    - And more...
    """,
    lifespan=lifespan,
)

# CORS
origins = settings.CORS_ORIGINS.split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api")


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "healthy",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    """Health check."""
    return {"status": "healthy"}
