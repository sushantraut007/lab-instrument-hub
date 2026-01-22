"""
Freezer Simulator
=================

Simulates a laboratory ultra-low temperature freezer.
"""

import random
from datetime import datetime
from typing import Dict, Any

from .base import BaseSimulator


class FreezerSimulator(BaseSimulator):
    """
    Simulates an ultra-low temperature freezer (-80°C).
    
    Generates temperature readings with realistic fluctuations,
    door open events, and occasional alarms.
    """
    
    def __init__(self, instrument_id: str, config: Dict[str, Any] = None):
        super().__init__(instrument_id, config)
        self.target_temp = config.get("target_temp", -80.0) if config else -80.0
        self.current_temp = self.target_temp
        self.door_open = False
        self.compressor_running = True
        
    def get_reading(self) -> Dict[str, Any]:
        """Generate a freezer temperature reading."""
        # Simulate temperature fluctuation
        if self.door_open:
            # Temperature rises when door is open
            self.current_temp = min(self.current_temp + random.uniform(0.5, 2.0), -20.0)
        else:
            # Normal operation - temperature fluctuates around target
            self.current_temp = self._add_noise(self.target_temp, 0.5)
            # Gradual return to target if above
            if self.current_temp > self.target_temp + 1:
                self.current_temp -= random.uniform(0.1, 0.5)
        
        # Random door open events (rare)
        if random.random() < 0.01:  # 1% chance
            self.door_open = True
        elif self.door_open and random.random() < 0.3:  # 30% chance to close
            self.door_open = False
        
        self.last_reading_time = datetime.utcnow()
        
        return {
            "reading_type": "temperature",
            "value": round(self.current_temp, 2),
            "unit": "°C",
            "timestamp": self.last_reading_time.isoformat(),
            "data": {
                "target_temperature": self.target_temp,
                "door_open": self.door_open,
                "compressor_running": self.compressor_running,
                "humidity": round(random.uniform(10, 30), 1),
            }
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get freezer status."""
        status = "running" if self.is_running else "offline"
        if self.door_open:
            status = "warning"
        if self.current_temp > self.target_temp + 10:
            status = "error"
        
        return {
            "status": status,
            "message": "Door open" if self.door_open else "Normal operation",
            "current_temperature": round(self.current_temp, 2),
            "target_temperature": self.target_temp,
            "door_open": self.door_open,
            "compressor_running": self.compressor_running,
        }
