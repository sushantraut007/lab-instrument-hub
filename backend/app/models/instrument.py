"""
Instrument Model
================

Model representing laboratory instruments.
"""

import uuid
import enum
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Enum, Text, Integer, Float, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from ..database import Base


class InstrumentType(str, enum.Enum):
    """Types of laboratory instruments."""
    HPLC = "hplc"  # High-Performance Liquid Chromatography
    GCMS = "gcms"  # Gas Chromatography-Mass Spectrometry
    SPECTROPHOTOMETER = "spectrophotometer"
    PCR = "pcr"  # Polymerase Chain Reaction
    CENTRIFUGE = "centrifuge"
    BALANCE = "balance"
    PH_METER = "ph_meter"
    INCUBATOR = "incubator"
    FREEZER = "freezer"
    AUTOCLAVE = "autoclave"
    FLOW_CYTOMETER = "flow_cytometer"
    SEQUENCER = "sequencer"
    PLATE_READER = "plate_reader"
    OTHER = "other"


class InstrumentStatus(str, enum.Enum):
    """Instrument operational status."""
    ONLINE = "online"
    OFFLINE = "offline"
    RUNNING = "running"
    IDLE = "idle"
    ERROR = "error"
    MAINTENANCE = "maintenance"
    CALIBRATING = "calibrating"


class Instrument(Base):
    """
    Instrument model representing a lab instrument.
    
    Attributes:
        id: Unique identifier
        name: Instrument name
        instrument_id: Unique instrument identifier (serial number)
        instrument_type: Type of instrument
        manufacturer: Manufacturer name
        model: Model number
        serial_number: Serial number
        status: Current operational status
        location: Physical location
        connection_type: How the instrument connects (serial, tcp, file, api)
        connection_config: Connection configuration (JSON)
        last_reading_at: Timestamp of last data reading
        last_maintenance_at: Last maintenance date
        next_maintenance_at: Next scheduled maintenance
        is_active: Whether instrument is active in the system
    """
    __tablename__ = "instruments"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    instrument_id = Column(String(100), unique=True, nullable=False, index=True)
    instrument_type = Column(Enum(InstrumentType), nullable=False)
    
    # Manufacturer info
    manufacturer = Column(String(255), nullable=True)
    model = Column(String(255), nullable=True)
    serial_number = Column(String(255), nullable=True)
    
    # Status
    status = Column(Enum(InstrumentStatus), default=InstrumentStatus.OFFLINE)
    status_message = Column(String(500), nullable=True)
    
    # Location
    location = Column(String(255), nullable=True)
    department = Column(String(255), nullable=True)
    
    # Connection
    connection_type = Column(String(50), default="simulator")  # serial, tcp, file, api, simulator
    connection_config = Column(JSONB, nullable=True)  # {"port": "COM3", "baud_rate": 9600}
    
    # Thresholds for alerts
    alert_thresholds = Column(JSONB, nullable=True)  # {"temperature": {"min": -85, "max": -75}}
    
    # Timestamps
    last_reading_at = Column(DateTime, nullable=True)
    last_maintenance_at = Column(DateTime, nullable=True)
    next_maintenance_at = Column(DateTime, nullable=True)
    
    # Metadata
    notes = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    readings = relationship("InstrumentReading", back_populates="instrument", order_by="desc(InstrumentReading.timestamp)")
    alerts = relationship("Alert", back_populates="instrument", order_by="desc(Alert.created_at)")
    
    def __repr__(self):
        return f"<Instrument {self.name} ({self.instrument_id})>"
