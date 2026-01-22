"""
Alert Model
===========

Model for instrument alerts and notifications.
"""

import uuid
import enum
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from ..database import Base


class AlertSeverity(str, enum.Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertStatus(str, enum.Enum):
    """Alert status."""
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SUPPRESSED = "suppressed"


class Alert(Base):
    """
    Alert model for instrument notifications.
    
    Attributes:
        id: Unique alert identifier
        instrument_id: Reference to the instrument
        severity: Alert severity level
        status: Current alert status
        alert_type: Type of alert (threshold, connection, error, etc.)
        title: Short alert title
        message: Detailed alert message
        data: Additional alert data
        acknowledged_by: User who acknowledged
        acknowledged_at: When acknowledged
        resolved_at: When resolved
    """
    __tablename__ = "alerts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    instrument_id = Column(UUID(as_uuid=True), ForeignKey("instruments.id"), nullable=False, index=True)
    
    # Alert details
    severity = Column(Enum(AlertSeverity), nullable=False, default=AlertSeverity.WARNING)
    status = Column(Enum(AlertStatus), nullable=False, default=AlertStatus.ACTIVE, index=True)
    alert_type = Column(String(100), nullable=False)  # threshold, connection_lost, error, maintenance_due
    
    # Message
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=True)
    data = Column(JSONB, nullable=True)  # Additional context data
    
    # Resolution
    acknowledged_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    acknowledged_at = Column(DateTime, nullable=True)
    resolved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    resolution_notes = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    instrument = relationship("Instrument", back_populates="alerts")
    
    def __repr__(self):
        return f"<Alert {self.severity.value}: {self.title}>"
