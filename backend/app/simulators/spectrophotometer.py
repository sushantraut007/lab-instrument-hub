"""
Spectrophotometer Simulator
===========================

Simulates a UV-Vis spectrophotometer.
"""

import random
import math
from datetime import datetime
from typing import Dict, Any, List

from .base import BaseSimulator


class SpectrophotometerSimulator(BaseSimulator):
    """
    Simulates a UV-Vis spectrophotometer.
    
    Generates absorbance readings and spectra.
    """
    
    def __init__(self, instrument_id: str, config: Dict[str, Any] = None):
        super().__init__(instrument_id, config)
        self.wavelength = 260  # nm
        self.mode = "single"  # single, scan
        self.lamp_status = {"uv": True, "vis": True}
        
    def get_reading(self) -> Dict[str, Any]:
        """Generate a spectrophotometer reading."""
        self.last_reading_time = datetime.utcnow()
        
        if self.mode == "single":
            return self._single_wavelength_reading()
        else:
            return self._scan_reading()
    
    def _single_wavelength_reading(self) -> Dict[str, Any]:
        """Generate single wavelength reading."""
        # Simulate absorbance (Beer-Lambert law simulation)
        base_abs = random.uniform(0.1, 2.5)
        absorbance = self._add_noise(base_abs, 1.0)
        transmittance = 10 ** (-absorbance) * 100
        
        # Calculate concentration (assuming known extinction coefficient)
        extinction = 0.02  # L/(g·cm) example
        path_length = 1.0  # cm
        concentration = absorbance / (extinction * path_length)
        
        return {
            "reading_type": "absorbance",
            "value": round(absorbance, 4),
            "unit": "AU",
            "timestamp": self.last_reading_time.isoformat(),
            "data": {
                "wavelength": self.wavelength,
                "absorbance": round(absorbance, 4),
                "transmittance": round(transmittance, 2),
                "concentration": round(concentration, 2),
                "concentration_unit": "mg/mL",
                "path_length": path_length,
            }
        }
    
    def _scan_reading(self) -> Dict[str, Any]:
        """Generate wavelength scan data."""
        wavelengths = list(range(200, 800, 5))
        spectrum = []
        
        # Simulate a protein-like spectrum with 280nm peak
        for wl in wavelengths:
            # Gaussian peak at 280nm
            peak_280 = 1.5 * math.exp(-((wl - 280) ** 2) / (2 * 20 ** 2))
            # Smaller peak at 260nm (nucleic acid contamination)
            peak_260 = 0.3 * math.exp(-((wl - 260) ** 2) / (2 * 15 ** 2))
            # Baseline
            baseline = 0.05
            
            absorbance = self._add_noise(peak_280 + peak_260 + baseline, 2.0)
            spectrum.append({
                "wavelength": wl,
                "absorbance": round(max(0, absorbance), 4)
            })
        
        # Calculate A260/A280 ratio
        a260 = next((s["absorbance"] for s in spectrum if s["wavelength"] == 260), 0)
        a280 = next((s["absorbance"] for s in spectrum if s["wavelength"] == 280), 1)
        ratio = a260 / a280 if a280 > 0 else 0
        
        return {
            "reading_type": "spectrum_scan",
            "value": round(ratio, 2),
            "unit": "A260/A280",
            "timestamp": self.last_reading_time.isoformat(),
            "data": {
                "scan_range": {"start": 200, "end": 800, "step": 5},
                "a260": round(a260, 4),
                "a280": round(a280, 4),
                "a260_a280_ratio": round(ratio, 2),
                "spectrum": spectrum[:20],  # First 20 points for preview
                "peak_wavelength": 280,
                "peak_absorbance": round(max(s["absorbance"] for s in spectrum), 4),
            }
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get spectrophotometer status."""
        return {
            "status": "running" if self.is_running else "idle",
            "message": f"Mode: {self.mode}, λ={self.wavelength}nm",
            "wavelength": self.wavelength,
            "mode": self.mode,
            "lamp_status": self.lamp_status,
        }
