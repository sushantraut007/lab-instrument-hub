"""
Alert Schemas
=============
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID
from pydantic import BaseModel

from ..models.alert import AlertSeverity, AlertStatus


class AlertResponse(BaseModel):
    id: UUID
    instrument_id: UUID
    severity: AlertSeverity
    status: AlertStatus
    alert_type: str
    title: str
    message: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    resolution_notes: Optional[str] = None
    created_at: datetime
    instrument_name: Optional[str] = None
    
    class Config:
        from_attributes = True


class AlertAcknowledge(BaseModel):
    notes: Optional[str] = None


class AlertResolve(BaseModel):
    resolution_notes: Optional[str] = None


class AlertListResponse(BaseModel):
    items: List[AlertResponse]
    total: int
    active_count: int
    critical_count: int
