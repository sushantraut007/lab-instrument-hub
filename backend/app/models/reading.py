"""
Instrument Reading Model
========================

Model for storing instrument data readings.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Float, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from ..database import Base


class InstrumentReading(Base):
    """
    Model for instrument data readings.
    
    Stores all data collected from instruments with flexible
    JSON storage for different data types.
    
    Attributes:
        id: Unique reading identifier
        instrument_id: Reference to the instrument
        timestamp: When the reading was taken
        reading_type: Type of reading (temperature, result, status, etc.)
        value: Primary numeric value (if applicable)
        unit: Unit of measurement
        data: Full reading data as JSON
        raw_data: Raw data string from instrument
        sample_id: Optional sample identifier
        batch_id: Optional batch identifier
        is_valid: Whether the reading passed validation
    """
    __tablename__ = "instrument_readings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    instrument_id = Column(UUID(as_uuid=True), ForeignKey("instruments.id"), nullable=False, index=True)
    
    # Timing
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    received_at = Column(DateTime, default=datetime.utcnow)
    
    # Reading details
    reading_type = Column(String(100), nullable=False, index=True)  # temperature, result, run_complete, etc.
    value = Column(Float, nullable=True)  # Primary numeric value
    unit = Column(String(50), nullable=True)  # °C, %, etc.
    
    # Full data
    data = Column(JSONB, nullable=True)  # Structured data
    raw_data = Column(Text, nullable=True)  # Raw string from instrument
    
    # Context
    sample_id = Column(String(100), nullable=True, index=True)
    batch_id = Column(String(100), nullable=True, index=True)
    run_id = Column(String(100), nullable=True)
    
    # Validation
    is_valid = Column(String(1), default="Y")
    validation_message = Column(String(500), nullable=True)
    
    # Relationships
    instrument = relationship("Instrument", back_populates="readings")
    
    def __repr__(self):
        return f"<Reading {self.reading_type}={self.value} at {self.timestamp}>"
