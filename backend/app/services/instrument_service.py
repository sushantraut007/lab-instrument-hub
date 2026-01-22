"""
Instrument Service
==================

Business logic for instrument operations.
"""

from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from ..models.instrument import Instrument, InstrumentStatus, InstrumentType
from ..models.reading import InstrumentReading
from ..models.alert import Alert, AlertStatus, AlertSeverity
from ..simulators import SIMULATORS


class InstrumentService:
    """Service for managing instruments and their data."""
    
    # Active simulators
    _simulators: Dict[str, Any] = {}
    
    def __init__(self, db: Session):
        self.db = db
    
    def start_instrument(self, instrument: Instrument):
        """Start data collection for an instrument."""
        simulator = self._get_simulator(instrument)
        if simulator:
            simulator.start()
            instrument.status = InstrumentStatus.RUNNING
    
    def stop_instrument(self, instrument: Instrument):
        """Stop data collection for an instrument."""
        key = str(instrument.id)
        if key in self._simulators:
            self._simulators[key].stop()
            del self._simulators[key]
        instrument.status = InstrumentStatus.IDLE
    
    def get_reading(self, instrument: Instrument) -> Optional[Dict[str, Any]]:
        """Get a reading from an instrument."""
        simulator = self._get_simulator(instrument)
        if simulator and simulator.is_running:
            return simulator.get_reading()
        return None
    
    def get_status(self, instrument: Instrument) -> Dict[str, Any]:
        """Get instrument status."""
        simulator = self._get_simulator(instrument)
        if simulator:
            return simulator.get_status()
        return {
            "status": instrument.status.value,
            "message": instrument.status_message or "Unknown",
        }
    
    def check_thresholds(self, instrument: Instrument, reading: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Check reading against thresholds and return alert if exceeded."""
        if not instrument.alert_thresholds:
            return None
        
        reading_type = reading.get("reading_type")
        value = reading.get("value")
        
        if value is None or reading_type not in instrument.alert_thresholds:
            return None
        
        thresholds = instrument.alert_thresholds[reading_type]
        min_val = thresholds.get("min")
        max_val = thresholds.get("max")
        
        if min_val is not None and value < min_val:
            return {
                "severity": "warning" if value > min_val - 5 else "critical",
                "title": f"{reading_type.title()} Below Threshold",
                "message": f"{instrument.name}: {reading_type} is {value} (min: {min_val})",
                "data": {
                    "reading_type": reading_type,
                    "value": value,
                    "threshold": min_val,
                    "direction": "below"
                }
            }
        
        if max_val is not None and value > max_val:
            return {
                "severity": "warning" if value < max_val + 5 else "critical",
                "title": f"{reading_type.title()} Above Threshold",
                "message": f"{instrument.name}: {reading_type} is {value} (max: {max_val})",
                "data": {
                    "reading_type": reading_type,
                    "value": value,
                    "threshold": max_val,
                    "direction": "above"
                }
            }
        
        return None
    
    def get_dashboard_summary(self) -> Dict[str, Any]:
        """Get summary statistics for dashboard."""
        total = self.db.query(Instrument).filter(Instrument.is_active == True).count()
        
        online = self.db.query(Instrument).filter(
            Instrument.is_active == True,
            Instrument.status.in_([InstrumentStatus.ONLINE, InstrumentStatus.RUNNING, InstrumentStatus.IDLE])
        ).count()
        
        errors = self.db.query(Instrument).filter(
            Instrument.is_active == True,
            Instrument.status == InstrumentStatus.ERROR
        ).count()
        
        active_alerts = self.db.query(Alert).filter(
            Alert.status == AlertStatus.ACTIVE
        ).count()
        
        critical_alerts = self.db.query(Alert).filter(
            Alert.status == AlertStatus.ACTIVE,
            Alert.severity == AlertSeverity.CRITICAL
        ).count()
        
        # Readings in last hour
        hour_ago = datetime.utcnow() - timedelta(hours=1)
        recent_readings = self.db.query(InstrumentReading).filter(
            InstrumentReading.timestamp >= hour_ago
        ).count()
        
        return {
            "total_instruments": total,
            "online_instruments": online,
            "offline_instruments": total - online,
            "error_instruments": errors,
            "active_alerts": active_alerts,
            "critical_alerts": critical_alerts,
            "readings_last_hour": recent_readings,
            "timestamp": datetime.utcnow().isoformat(),
        }
    
    def _get_simulator(self, instrument: Instrument):
        """Get or create simulator for instrument."""
        key = str(instrument.id)
        
        if key not in self._simulators:
            # Map instrument type to simulator
            type_map = {
                InstrumentType.FREEZER: "freezer",
                InstrumentType.INCUBATOR: "freezer",  # Use freezer sim with different config
                InstrumentType.PCR: "pcr",
                InstrumentType.BALANCE: "balance",
                InstrumentType.PH_METER: "ph_meter",
                InstrumentType.SPECTROPHOTOMETER: "spectrophotometer",
            }
            
            sim_name = type_map.get(instrument.instrument_type, "freezer")
            sim_class = SIMULATORS.get(sim_name)
            
            if sim_class:
                self._simulators[key] = sim_class(
                    instrument.instrument_id,
                    instrument.connection_config
                )
                self._simulators[key].start()
        
        return self._simulators.get(key)
