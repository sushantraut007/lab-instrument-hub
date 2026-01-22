"""
Instrument API Tests
====================
"""

import pytest


def test_create_instrument(client, auth_headers):
    """Test creating an instrument."""
    response = client.post(
        "/api/instruments",
        json={
            "name": "Test Freezer",
            "instrument_type": "freezer",
            "location": "Lab 101",
            "manufacturer": "Thermo Fisher",
        },
        headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Freezer"
    assert data["instrument_type"] == "freezer"
    assert "instrument_id" in data


def test_list_instruments(client, auth_headers):
    """Test listing instruments."""
    # Create an instrument first
    client.post(
        "/api/instruments",
        json={"name": "Test PCR", "instrument_type": "pcr"},
        headers=auth_headers
    )
    
    response = client.get("/api/instruments")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data


def test_get_instrument(client, auth_headers):
    """Test getting a single instrument."""
    # Create first
    create_response = client.post(
        "/api/instruments",
        json={"name": "Test Balance", "instrument_type": "balance"},
        headers=auth_headers
    )
    instrument_id = create_response.json()["instrument_id"]
    
    response = client.get(f"/api/instruments/{instrument_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Test Balance"


def test_update_instrument(client, auth_headers):
    """Test updating an instrument."""
    # Create first
    create_response = client.post(
        "/api/instruments",
        json={"name": "Old Name", "instrument_type": "ph_meter"},
        headers=auth_headers
    )
    instrument_id = create_response.json()["instrument_id"]
    
    # Update
    response = client.put(
        f"/api/instruments/{instrument_id}",
        json={"name": "New Name", "location": "Lab 202"},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["name"] == "New Name"
    assert response.json()["location"] == "Lab 202"


def test_delete_instrument(client, auth_headers):
    """Test deleting (deactivating) an instrument."""
    # Create first
    create_response = client.post(
        "/api/instruments",
        json={"name": "To Delete", "instrument_type": "spectrophotometer"},
        headers=auth_headers
    )
    instrument_id = create_response.json()["instrument_id"]
    
    # Delete
    response = client.delete(f"/api/instruments/{instrument_id}", headers=auth_headers)
    assert response.status_code == 204
    
    # Should not be found
    get_response = client.get(f"/api/instruments/{instrument_id}")
    assert get_response.status_code == 404
