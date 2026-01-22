"""
Simulator Tests
===============
"""

import pytest
from app.simulators import (
    FreezerSimulator,
    PCRSimulator,
    BalanceSimulator,
    PHMeterSimulator,
    SpectrophotometerSimulator,
)


def test_freezer_simulator():
    """Test freezer simulator."""
    sim = FreezerSimulator("TEST-001", {"target_temp": -80})
    sim.start()
    
    reading = sim.get_reading()
    
    assert reading["reading_type"] == "temperature"
    assert reading["unit"] == "°C"
    assert reading["value"] is not None
    assert reading["value"] < 0  # Should be negative
    
    status = sim.get_status()
    assert "current_temperature" in status


def test_pcr_simulator():
    """Test PCR simulator."""
    sim = PCRSimulator("TEST-002", {"total_cycles": 35})
    sim.start()
    
    reading = sim.get_reading()
    
    assert reading["reading_type"] in ["status", "cycle_update"]
    assert reading["timestamp"] is not None
    
    status = sim.get_status()
    assert "block_temperature" in status


def test_balance_simulator():
    """Test balance simulator."""
    sim = BalanceSimulator("TEST-003")
    sim.start()
    
    reading = sim.get_reading()
    
    assert reading["reading_type"] == "weight"
    assert reading["unit"] == "g"
    assert "is_stable" in reading["data"]


def test_ph_meter_simulator():
    """Test pH meter simulator."""
    sim = PHMeterSimulator("TEST-004")
    sim.start()
    
    reading = sim.get_reading()
    
    assert reading["reading_type"] == "ph"
    assert reading["unit"] == "pH"
    assert 0 <= reading["value"] <= 14


def test_spectrophotometer_simulator():
    """Test spectrophotometer simulator."""
    sim = SpectrophotometerSimulator("TEST-005")
    sim.start()
    
    reading = sim.get_reading()
    
    assert reading["reading_type"] == "absorbance"
    assert reading["unit"] == "AU"
    assert reading["value"] >= 0
