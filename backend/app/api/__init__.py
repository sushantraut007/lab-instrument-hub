"""
API Routes
==========
"""

from fastapi import APIRouter

from .auth import router as auth_router
from .instruments import router as instruments_router
from .readings import router as readings_router
from .alerts import router as alerts_router
from .websocket import router as ws_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(instruments_router, prefix="/instruments", tags=["Instruments"])
api_router.include_router(readings_router, prefix="/readings", tags=["Readings"])
api_router.include_router(alerts_router, prefix="/alerts", tags=["Alerts"])
api_router.include_router(ws_router, prefix="/ws", tags=["WebSocket"])

__all__ = ["api_router"]
