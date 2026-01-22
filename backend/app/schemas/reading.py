"""
Reading Schemas
===============
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID
from pydantic import BaseModel


class ReadingBase(BaseModel):
    reading_type: str
    value: Optional[float] = None
    unit: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    sample_id: Optional[str] = None
    batch_id: Optional[str] = None
    run_id: Optional[str] = None


class ReadingCreate(ReadingBase):
    instrument_id: UUID
    timestamp: Optional[datetime] = None
    raw_data: Optional[str] = None


class ReadingResponse(ReadingBase):
    id: UUID
    instrument_id: UUID
    timestamp: datetime
    received_at: datetime
    raw_data: Optional[str] = None
    is_valid: str
    validation_message: Optional[str] = None
    instrument_name: Optional[str] = None
    
    class Config:
        from_attributes = True


class ReadingListResponse(BaseModel):
    items: List[ReadingResponse]
    total: int
    page: int
    page_size: int
