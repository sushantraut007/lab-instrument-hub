"""
Alerts API
==========
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.alert import Alert, AlertStatus, AlertSeverity
from ..models.instrument import Instrument
from ..models.user import User
from ..schemas.alert import AlertResponse, AlertAcknowledge, AlertResolve, AlertListResponse
from .deps import get_current_user, require_auth

router = APIRouter()


@router.get("", response_model=AlertListResponse)
async def list_alerts(
    db: Session = Depends(get_db),
    status: Optional[str] = None,
    severity: Optional[str] = None,
    instrument_id: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    user: Optional[User] = Depends(get_current_user)
):
    """List all alerts."""
    query = db.query(Alert)
    
    if status:
        query = query.filter(Alert.status == status)
    
    if severity:
        query = query.filter(Alert.severity == severity)
    
    if instrument_id:
        try:
            uuid_id = UUID(instrument_id)
            query = query.filter(Alert.instrument_id == uuid_id)
        except ValueError:
            instrument = db.query(Instrument).filter(
                Instrument.instrument_id == instrument_id
            ).first()
            if instrument:
                query = query.filter(Alert.instrument_id == instrument.id)
    
    total = query.count()
    active_count = query.filter(Alert.status == AlertStatus.ACTIVE).count()
    critical_count = query.filter(
        Alert.status == AlertStatus.ACTIVE,
        Alert.severity == AlertSeverity.CRITICAL
    ).count()
    
    alerts = query.order_by(Alert.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = []
    for alert in alerts:
        instrument = db.query(Instrument).filter(
            Instrument.id == alert.instrument_id
        ).first()
        items.append(AlertResponse(
            **alert.__dict__,
            instrument_name=instrument.name if instrument else None
        ))
    
    return AlertListResponse(
        items=items,
        total=total,
        active_count=active_count,
        critical_count=critical_count
    )


@router.get("/active")
async def get_active_alerts(
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_current_user)
):
    """Get all active alerts."""
    alerts = db.query(Alert).filter(
        Alert.status == AlertStatus.ACTIVE
    ).order_by(Alert.severity.desc(), Alert.created_at.desc()).all()
    
    items = []
    for alert in alerts:
        instrument = db.query(Instrument).filter(
            Instrument.id == alert.instrument_id
        ).first()
        items.append({
            "id": str(alert.id),
            "instrument_id": str(alert.instrument_id),
            "instrument_name": instrument.name if instrument else None,
            "severity": alert.severity.value,
            "alert_type": alert.alert_type,
            "title": alert.title,
            "message": alert.message,
            "created_at": alert.created_at.isoformat(),
        })
    
    return {
        "count": len(items),
        "critical": sum(1 for a in alerts if a.severity == AlertSeverity.CRITICAL),
        "warning": sum(1 for a in alerts if a.severity == AlertSeverity.WARNING),
        "alerts": items
    }


@router.post("/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: str,
    data: AlertAcknowledge,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth)
):
    """Acknowledge an alert."""
    alert = db.query(Alert).filter(Alert.id == UUID(alert_id)).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.status = AlertStatus.ACKNOWLEDGED
    alert.acknowledged_by = user.id
    alert.acknowledged_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Alert acknowledged"}


@router.post("/{alert_id}/resolve")
async def resolve_alert(
    alert_id: str,
    data: AlertResolve,
    db: Session = Depends(get_db),
    user: User = Depends(require_auth)
):
    """Resolve an alert."""
    alert = db.query(Alert).filter(Alert.id == UUID(alert_id)).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.status = AlertStatus.RESOLVED
    alert.resolved_by = user.id
    alert.resolved_at = datetime.utcnow()
    alert.resolution_notes = data.resolution_notes
    
    db.commit()
    
    return {"message": "Alert resolved"}
