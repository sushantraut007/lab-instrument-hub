"""
Instrument Schemas
==================
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID
from pydantic import BaseModel

from ..models.instrument import InstrumentType, InstrumentStatus


class InstrumentBase(BaseModel):
    name: str
    instrument_type: InstrumentType
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    location: Optional[str] = None
    department: Optional[str] = None
    connection_type: str = "simulator"
    connection_config: Optional[Dict[str, Any]] = None
    alert_thresholds: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class InstrumentCreate(InstrumentBase):
    instrument_id: Optional[str] = None  # Auto-generated if not provided


class InstrumentUpdate(BaseModel):
    name: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    location: Optional[str] = None
    department: Optional[str] = None
    status: Optional[InstrumentStatus] = None
    status_message: Optional[str] = None
    connection_config: Optional[Dict[str, Any]] = None
    alert_thresholds: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class InstrumentResponse(InstrumentBase):
    id: UUID
    instrument_id: str
    status: InstrumentStatus
    status_message: Optional[str] = None
    last_reading_at: Optional[datetime] = None
    last_maintenance_at: Optional[datetime] = None
    next_maintenance_at: Optional[datetime] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    active_alerts_count: int = 0
    latest_reading: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True


class InstrumentListResponse(BaseModel):
    items: List[InstrumentResponse]
    total: int
    online_count: int
    offline_count: int
    error_count: int
