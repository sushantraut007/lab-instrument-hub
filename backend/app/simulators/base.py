"""
Base Simulator
==============

Abstract base class for instrument simulators.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime
import random


class BaseSimulator(ABC):
    """Base class for all instrument simulators."""
    
    def __init__(self, instrument_id: str, config: Optional[Dict[str, Any]] = None):
        self.instrument_id = instrument_id
        self.config = config or {}
        self.is_running = False
        self.last_reading_time: Optional[datetime] = None
    
    @abstractmethod
    def get_reading(self) -> Dict[str, Any]:
        """
        Generate a simulated reading.
        
        Returns:
            Dictionary containing reading data.
        """
        pass
    
    @abstractmethod
    def get_status(self) -> Dict[str, Any]:
        """
        Get current instrument status.
        
        Returns:
            Dictionary with status information.
        """
        pass
    
    def start(self):
        """Start the simulator."""
        self.is_running = True
    
    def stop(self):
        """Stop the simulator."""
        self.is_running = False
    
    def _add_noise(self, value: float, noise_percent: float = 1.0) -> float:
        """Add random noise to a value."""
        noise = value * (noise_percent / 100) * random.uniform(-1, 1)
        return value + noise
    
    def _random_drift(self, base_value: float, drift_range: float = 0.5) -> float:
        """Add gradual drift to simulate real instrument behavior."""
        drift = random.uniform(-drift_range, drift_range)
        return base_value + drift
