"""
PCR Simulator
=============

Simulates a PCR (Polymerase Chain Reaction) thermal cycler.
"""

import random
from datetime import datetime
from typing import Dict, Any

from .base import BaseSimulator


class PCRSimulator(BaseSimulator):
    """
    Simulates a PCR thermal cycler.
    
    Generates cycle data, temperature readings, and run results.
    """
    
    def __init__(self, instrument_id: str, config: Dict[str, Any] = None):
        super().__init__(instrument_id, config)
        self.current_cycle = 0
        self.total_cycles = config.get("total_cycles", 35) if config else 35
        self.current_step = "idle"  # denaturation, annealing, extension
        self.block_temp = 25.0
        self.lid_temp = 105.0
        self.run_id = None
        self.samples = []
        
    def start_run(self, run_id: str, num_samples: int = 96):
        """Start a PCR run."""
        self.run_id = run_id
        self.current_cycle = 0
        self.samples = [f"S{i+1:03d}" for i in range(num_samples)]
        self.is_running = True
        self.current_step = "denaturation"
    
    def get_reading(self) -> Dict[str, Any]:
        """Generate a PCR reading."""
        self.last_reading_time = datetime.utcnow()
        
        if not self.is_running:
            return {
                "reading_type": "status",
                "value": None,
                "unit": None,
                "timestamp": self.last_reading_time.isoformat(),
                "data": {
                    "status": "idle",
                    "block_temperature": round(self.block_temp, 1),
                    "lid_temperature": round(self.lid_temp, 1),
                }
            }
        
        # Simulate cycle progression
        steps = ["denaturation", "annealing", "extension"]
        step_temps = {"denaturation": 95.0, "annealing": 55.0, "extension": 72.0}
        
        # Progress through steps
        current_step_idx = steps.index(self.current_step)
        if random.random() < 0.3:  # 30% chance to progress
            if current_step_idx < len(steps) - 1:
                self.current_step = steps[current_step_idx + 1]
            else:
                self.current_step = steps[0]
                self.current_cycle += 1
        
        self.block_temp = self._add_noise(step_temps[self.current_step], 0.2)
        
        # Check if run complete
        if self.current_cycle >= self.total_cycles:
            self.is_running = False
            return self._generate_results()
        
        return {
            "reading_type": "cycle_update",
            "value": self.current_cycle,
            "unit": "cycle",
            "timestamp": self.last_reading_time.isoformat(),
            "run_id": self.run_id,
            "data": {
                "current_cycle": self.current_cycle,
                "total_cycles": self.total_cycles,
                "current_step": self.current_step,
                "block_temperature": round(self.block_temp, 1),
                "lid_temperature": round(self.lid_temp, 1),
                "progress_percent": round((self.current_cycle / self.total_cycles) * 100, 1),
            }
        }
    
    def _generate_results(self) -> Dict[str, Any]:
        """Generate PCR run results."""
        results = []
        for sample in self.samples[:12]:  # First 12 samples
            ct_value = random.uniform(15, 35) if random.random() > 0.1 else None
            results.append({
                "sample_id": sample,
                "ct_value": round(ct_value, 2) if ct_value else None,
                "result": "positive" if ct_value and ct_value < 30 else "negative" if ct_value else "undetermined",
            })
        
        return {
            "reading_type": "run_complete",
            "value": self.total_cycles,
            "unit": "cycles",
            "timestamp": self.last_reading_time.isoformat(),
            "run_id": self.run_id,
            "data": {
                "total_cycles": self.total_cycles,
                "duration_minutes": random.randint(45, 90),
                "samples_processed": len(self.samples),
                "results_preview": results,
            }
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get PCR status."""
        return {
            "status": "running" if self.is_running else "idle",
            "message": f"Cycle {self.current_cycle}/{self.total_cycles} - {self.current_step}" if self.is_running else "Ready",
            "run_id": self.run_id,
            "current_cycle": self.current_cycle,
            "total_cycles": self.total_cycles,
            "block_temperature": round(self.block_temp, 1),
        }
