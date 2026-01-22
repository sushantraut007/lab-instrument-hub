"""
Balance Simulator
=================

Simulates a laboratory analytical balance.
"""

import random
from datetime import datetime
from typing import Dict, Any

from .base import BaseSimulator


class BalanceSimulator(BaseSimulator):
    """
    Simulates an analytical balance.
    
    Generates weight readings with stability indicators.
    """
    
    def __init__(self, instrument_id: str, config: Dict[str, Any] = None):
        super().__init__(instrument_id, config)
        self.current_weight = 0.0
        self.tare_weight = 0.0
        self.is_stable = True
        self.unit = "g"
        self.precision = 4  # decimal places
        
    def place_sample(self, weight: float):
        """Simulate placing a sample on the balance."""
        self.current_weight = weight
        self.is_stable = False
    
    def tare(self):
        """Tare the balance."""
        self.tare_weight = self.current_weight
    
    def get_reading(self) -> Dict[str, Any]:
        """Generate a balance reading."""
        self.last_reading_time = datetime.utcnow()
        
        # Simulate random sample placement
        if random.random() < 0.1:  # 10% chance of new sample
            self.current_weight = random.uniform(0.1, 500)
            self.is_stable = False
        
        # Simulate stabilization
        if not self.is_stable:
            # Add some noise while stabilizing
            reading = self._add_noise(self.current_weight, 0.5)
            if random.random() < 0.3:  # 30% chance to stabilize
                self.is_stable = True
        else:
            # Stable reading with minimal noise
            reading = self._add_noise(self.current_weight, 0.01)
        
        net_weight = reading - self.tare_weight
        
        return {
            "reading_type": "weight",
            "value": round(net_weight, self.precision),
            "unit": self.unit,
            "timestamp": self.last_reading_time.isoformat(),
            "data": {
                "gross_weight": round(reading, self.precision),
                "tare_weight": round(self.tare_weight, self.precision),
                "net_weight": round(net_weight, self.precision),
                "is_stable": self.is_stable,
                "stability_indicator": "●" if self.is_stable else "○",
            }
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get balance status."""
        return {
            "status": "running" if self.is_running else "idle",
            "message": "Stable" if self.is_stable else "Stabilizing...",
            "current_weight": round(self.current_weight - self.tare_weight, self.precision),
            "unit": self.unit,
            "is_stable": self.is_stable,
        }
