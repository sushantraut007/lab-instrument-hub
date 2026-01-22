"""
Readings API
============
"""

from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.reading import InstrumentReading
from ..models.instrument import Instrument
from ..models.user import User
from ..schemas.reading import ReadingCreate, ReadingResponse, ReadingListResponse
from .deps import get_current_user

router = APIRouter()


@router.post("", response_model=ReadingResponse, status_code=201)
async def create_reading(
    data: ReadingCreate,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user)
):
    """Create a new reading."""
    # Verify instrument exists
    instrument = db.query(Instrument).filter(Instrument.id == data.instrument_id).first()
    if not instrument:
        raise HTTPException(status_code=404, detail="Instrument not found")
    
    reading = InstrumentReading(
        instrument_id=data.instrument_id,
        timestamp=data.timestamp or datetime.utcnow(),
        reading_type=data.reading_type,
        value=data.value,
        unit=data.unit,
        data=data.data,
        raw_data=data.raw_data,
        sample_id=data.sample_id,
        batch_id=data.batch_id,
        run_id=data.run_id,
    )
    
    db.add(reading)
    
    # Update instrument last reading time
    instrument.last_reading_at = reading.timestamp
    
    db.commit()
    db.refresh(reading)
    
    return ReadingResponse(
        **reading.__dict__,
        instrument_name=instrument.name
    )


@router.get("", response_model=ReadingListResponse)
async def list_readings(
    db: Session = Depends(get_db),
    instrument_id: Optional[str] = None,
    reading_type: Optional[str] = None,
    sample_id: Optional[str] = None,
    hours: int = Query(24, ge=1, le=720),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    user: Optional[User] = Depends(get_current_user)
):
    """List readings with filtering."""
    query = db.query(InstrumentReading)
    
    # Time filter
    since = datetime.utcnow() - timedelta(hours=hours)
    query = query.filter(InstrumentReading.timestamp >= since)
    
    # Filters
    if instrument_id:
        try:
            uuid_id = UUID(instrument_id)
            query = query.filter(InstrumentReading.instrument_id == uuid_id)
        except ValueError:
            instrument = db.query(Instrument).filter(
                Instrument.instrument_id == instrument_id
            ).first()
            if instrument:
                query = query.filter(InstrumentReading.instrument_id == instrument.id)
    
    if reading_type:
        query = query.filter(InstrumentReading.reading_type == reading_type)
    
    if sample_id:
        query = query.filter(InstrumentReading.sample_id == sample_id)
    
    # Get total
    total = query.count()
    
    # Paginate
    readings = query.order_by(
        InstrumentReading.timestamp.desc()
    ).offset((page - 1) * page_size).limit(page_size).all()
    
    # Build response
    items = []
    for reading in readings:
        instrument = db.query(Instrument).filter(
            Instrument.id == reading.instrument_id
        ).first()
        items.append(ReadingResponse(
            **reading.__dict__,
            instrument_name=instrument.name if instrument else None
        ))
    
    return ReadingListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/instruments/{instrument_id}/history")
async def get_reading_history(
    instrument_id: str,
    reading_type: Optional[str] = None,
    hours: int = Query(24, ge=1, le=720),
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user)
):
    """Get reading history for charts."""
    # Find instrument
    try:
        uuid_id = UUID(instrument_id)
        instrument = db.query(Instrument).filter(Instrument.id == uuid_id).first()
    except ValueError:
        instrument = db.query(Instrument).filter(
            Instrument.instrument_id == instrument_id
        ).first()
    
    if not instrument:
        raise HTTPException(status_code=404, detail="Instrument not found")
    
    since = datetime.utcnow() - timedelta(hours=hours)
    
    query = db.query(InstrumentReading).filter(
        InstrumentReading.instrument_id == instrument.id,
        InstrumentReading.timestamp >= since,
        InstrumentReading.value.isnot(None)
    )
    
    if reading_type:
        query = query.filter(InstrumentReading.reading_type == reading_type)
    
    readings = query.order_by(InstrumentReading.timestamp.asc()).all()
    
    return {
        "instrument_id": str(instrument.id),
        "instrument_name": instrument.name,
        "reading_type": reading_type,
        "hours": hours,
        "data": [
            {
                "timestamp": r.timestamp.isoformat(),
                "value": r.value,
                "unit": r.unit,
            }
            for r in readings
        ]
    }
