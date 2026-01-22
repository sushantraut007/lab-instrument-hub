"""
Instruments API
===============
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from ..database import get_db
from ..models.instrument import Instrument, InstrumentStatus, InstrumentType
from ..models.reading import InstrumentReading
from ..models.alert import Alert, AlertStatus
from ..models.user import User
from ..schemas.instrument import InstrumentCreate, InstrumentUpdate, InstrumentResponse, InstrumentListResponse
from ..services.instrument_service import InstrumentService
from .deps import get_current_user, require_auth

router = APIRouter()


def generate_instrument_id(db: Session, instrument_type: InstrumentType) -> str:
    """Generate unique instrument ID."""
    prefix = instrument_type.value.upper()[:3]
    count = db.query(Instrument).filter(
        Instrument.instrument_id.like(f"{prefix}-%")
    ).count()
    return f"{prefix}-{count + 1:04d}"


@router.post("", response_model=InstrumentResponse, status_code=status.HTTP_201_CREATED)
async def create_instrument(
    data: InstrumentCreate,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user)
):
    """Create a new instrument."""
    instrument_id = data.instrument_id or generate_instrument_id(db, data.instrument_type)
    
    if db.query(Instrument).filter(Instrument.instrument_id == instrument_id).first():
        raise HTTPException(status_code=400, detail="Instrument ID already exists")
    
    instrument = Instrument(
        instrument_id=instrument_id,
        name=data.name,
        instrument_type=data.instrument_type,
        manufacturer=data.manufacturer,
        model=data.model,
        serial_number=data.serial_number,
        location=data.location,
        department=data.department,
        connection_type=data.connection_type,
        connection_config=data.connection_config,
        alert_thresholds=data.alert_thresholds,
        notes=data.notes,
    )
    
    db.add(instrument)
    db.commit()
    db.refresh(instrument)
    
    return _build_instrument_response(instrument, db)


@router.get("", response_model=InstrumentListResponse)
async def list_instruments(
    db: Session = Depends(get_db),
    search: Optional[str] = None,
    instrument_type: Optional[str] = None,
    status: Optional[str] = None,
    user: Optional[User] = Depends(get_current_user)
):
    """List all instruments."""
    query = db.query(Instrument).filter(Instrument.is_active == True)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Instrument.name.ilike(search_term),
                Instrument.instrument_id.ilike(search_term),
                Instrument.location.ilike(search_term),
            )
        )
    
    if instrument_type:
        query = query.filter(Instrument.instrument_type == instrument_type)
    
    if status:
        query = query.filter(Instrument.status == status)
    
    instruments = query.order_by(Instrument.name).all()
    
    # Build response with counts
    items = [_build_instrument_response(i, db) for i in instruments]
    
    online_count = sum(1 for i in instruments if i.status in [InstrumentStatus.ONLINE, InstrumentStatus.RUNNING, InstrumentStatus.IDLE])
    offline_count = sum(1 for i in instruments if i.status == InstrumentStatus.OFFLINE)
    error_count = sum(1 for i in instruments if i.status == InstrumentStatus.ERROR)
    
    return InstrumentListResponse(
        items=items,
        total=len(instruments),
        online_count=online_count,
        offline_count=offline_count,
        error_count=error_count
    )


@router.get("/{instrument_id}", response_model=InstrumentResponse)
async def get_instrument(
    instrument_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user)
):
    """Get instrument by ID."""
    instrument = _get_instrument(db, instrument_id)
    return _build_instrument_response(instrument, db)


@router.put("/{instrument_id}", response_model=InstrumentResponse)
async def update_instrument(
    instrument_id: str,
    data: InstrumentUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth)
):
    """Update an instrument."""
    instrument = _get_instrument(db, instrument_id)
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(instrument, field, value)
    
    db.commit()
    db.refresh(instrument)
    
    return _build_instrument_response(instrument, db)


@router.delete("/{instrument_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_instrument(
    instrument_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth)
):
    """Deactivate an instrument."""
    instrument = _get_instrument(db, instrument_id)
    instrument.is_active = False
    db.commit()
    return None


@router.post("/{instrument_id}/start")
async def start_instrument(
    instrument_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user)
):
    """Start instrument data collection."""
    instrument = _get_instrument(db, instrument_id)
    
    service = InstrumentService(db)
    service.start_instrument(instrument)
    
    instrument.status = InstrumentStatus.RUNNING
    db.commit()
    
    return {"message": f"Instrument {instrument.name} started"}


@router.post("/{instrument_id}/stop")
async def stop_instrument(
    instrument_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user)
):
    """Stop instrument data collection."""
    instrument = _get_instrument(db, instrument_id)
    
    service = InstrumentService(db)
    service.stop_instrument(instrument)
    
    instrument.status = InstrumentStatus.IDLE
    db.commit()
    
    return {"message": f"Instrument {instrument.name} stopped"}


def _get_instrument(db: Session, instrument_id: str) -> Instrument:
    """Get instrument by ID or UUID."""
    try:
        uuid_id = UUID(instrument_id)
        instrument = db.query(Instrument).filter(Instrument.id == uuid_id).first()
    except ValueError:
        instrument = db.query(Instrument).filter(Instrument.instrument_id == instrument_id).first()
    
    if not instrument or not instrument.is_active:
        raise HTTPException(status_code=404, detail="Instrument not found")
    
    return instrument


def _build_instrument_response(instrument: Instrument, db: Session) -> InstrumentResponse:
    """Build instrument response with additional data."""
    # Get active alerts count
    active_alerts = db.query(Alert).filter(
        Alert.instrument_id == instrument.id,
        Alert.status == AlertStatus.ACTIVE
    ).count()
    
    # Get latest reading
    latest_reading = db.query(InstrumentReading).filter(
        InstrumentReading.instrument_id == instrument.id
    ).order_by(InstrumentReading.timestamp.desc()).first()
    
    latest_data = None
    if latest_reading:
        latest_data = {
            "reading_type": latest_reading.reading_type,
            "value": latest_reading.value,
            "unit": latest_reading.unit,
            "timestamp": latest_reading.timestamp.isoformat(),
        }
    
    return InstrumentResponse(
        **instrument.__dict__,
        active_alerts_count=active_alerts,
        latest_reading=latest_data
    )
