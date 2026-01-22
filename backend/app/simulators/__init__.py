"""
Instrument Simulators
=====================

Simulated instruments for testing and demonstration.
"""

from .base import BaseSimulator
from .freezer import FreezerSimulator
from .pcr import PCRSimulator
from .balance import BalanceSimulator
from .ph_meter import PHMeterSimulator
from .spectrophotometer import SpectrophotometerSimulator

SIMULATORS = {
    "freezer": FreezerSimulator,
    "pcr": PCRSimulator,
    "balance": BalanceSimulator,
    "ph_meter": PHMeterSimulator,
    "spectrophotometer": SpectrophotometerSimulator,
}

__all__ = [
    "BaseSimulator",
    "FreezerSimulator",
    "PCRSimulator",
    "BalanceSimulator",
    "PHMeterSimulator",
    "SpectrophotometerSimulator",
    "SIMULATORS",
]
