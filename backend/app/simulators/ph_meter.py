"""
pH Meter Simulator
==================

Simulates a laboratory pH meter.
"""

import random
from datetime import datetime
from typing import Dict, Any

from .base import BaseSimulator


class PHMeterSimulator(BaseSimulator):
    """
    Simulates a pH meter.
    
    Generates pH readings with temperature compensation.
    """
    
    def __init__(self, instrument_id: str, config: Dict[str, Any] = None):
        super().__init__(instrument_id, config)
        self.current_ph = 7.0
        self.temperature = 25.0
        self.is_calibrated = True
        self.electrode_status = "good"
        
    def get_reading(self) -> Dict[str, Any]:
        """Generate a pH reading."""
        self.last_reading_time = datetime.utcnow()
        
        # Simulate different pH values (buffer solutions, samples)
        if random.random() < 0.05:  # 5% chance of new sample
            self.current_ph = random.choice([4.0, 7.0, 10.0, random.uniform(2, 12)])
        
        # Add noise and temperature variation
        ph_reading = self._add_noise(self.current_ph, 0.5)
        self.temperature = self._add_noise(25.0, 2.0)
        
        # Simulate electrode degradation (rare)
        if random.random() < 0.001:
            self.electrode_status = random.choice(["good", "fair", "needs_replacement"])
        
        return {
            "reading_type": "ph",
            "value": round(ph_reading, 2),
            "unit": "pH",
            "timestamp": self.last_reading_time.isoformat(),
            "data": {
                "ph": round(ph_reading, 2),
                "temperature": round(self.temperature, 1),
                "temperature_compensated": True,
                "electrode_status": self.electrode_status,
                "is_calibrated": self.is_calibrated,
                "mv_reading": round((7.0 - ph_reading) * 59.16, 1),  # Nernst equation approximation
            }
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get pH meter status."""
        status = "running" if self.is_running else "idle"
        if self.electrode_status == "needs_replacement":
            status = "warning"
        
        return {
            "status": status,
            "message": f"Electrode: {self.electrode_status}",
            "current_ph": round(self.current_ph, 2),
            "temperature": round(self.temperature, 1),
            "is_calibrated": self.is_calibrated,
            "electrode_status": self.electrode_status,
        }
