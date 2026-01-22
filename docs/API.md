# Lab Instrument Hub - API Documentation

## Overview

The Lab Instrument Integration Hub provides a RESTful API for managing laboratory instruments, collecting data, and monitoring alerts.

**Base URL**: `http://localhost:8000/api`

## Authentication

### Login

```http
POST /auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}
```

**Response**:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "admin@example.com",
    "username": "admin",
    "role": "admin"
  }
}
```

### Using Authentication

Include the token in the Authorization header:
```http
Authorization: Bearer <access_token>
```

## Instruments

### List Instruments

```http
GET /instruments
```

**Query Parameters**:
- `search` - Search by name, ID, or location
- `instrument_type` - Filter by type (freezer, pcr, balance, etc.)
- `status` - Filter by status (online, offline, running, error)

**Response**:
```json
{
  "items": [...],
  "total": 10,
  "online_count": 8,
  "offline_count": 1,
  "error_count": 1
}
```

### Create Instrument

```http
POST /instruments
Content-Type: application/json
Authorization: Bearer <token>

{
  "name": "Ultra-Low Freezer 1",
  "instrument_type": "freezer",
  "manufacturer": "Thermo Fisher",
  "model": "ULT2090",
  "location": "Lab 101",
  "alert_thresholds": {
    "temperature": {"min": -85, "max": -75}
  }
}
```

### Get Instrument

```http
GET /instruments/{instrument_id}
```

### Update Instrument

```http
PUT /instruments/{instrument_id}
Content-Type: application/json
Authorization: Bearer <token>

{
  "name": "New Name",
  "location": "Lab 202"
}
```

### Start/Stop Instrument

```http
POST /instruments/{instrument_id}/start
POST /instruments/{instrument_id}/stop
```

## Readings

### List Readings

```http
GET /readings
```

**Query Parameters**:
- `instrument_id` - Filter by instrument
- `reading_type` - Filter by type
- `sample_id` - Filter by sample
- `hours` - Time range (default: 24)
- `page` - Page number
- `page_size` - Results per page

### Get Reading History (for charts)

```http
GET /readings/instruments/{instrument_id}/history?hours=24
```

**Response**:
```json
{
  "instrument_id": "uuid",
  "instrument_name": "Freezer 1",
  "data": [
    {"timestamp": "2026-01-22T10:00:00", "value": -80.2, "unit": "°C"},
    {"timestamp": "2026-01-22T10:05:00", "value": -80.1, "unit": "°C"}
  ]
}
```

## Alerts

### List Alerts

```http
GET /alerts
```

**Query Parameters**:
- `status` - Filter by status (active, acknowledged, resolved)
- `severity` - Filter by severity (info, warning, error, critical)
- `instrument_id` - Filter by instrument

### Get Active Alerts

```http
GET /alerts/active
```

### Acknowledge Alert

```http
POST /alerts/{alert_id}/acknowledge
Authorization: Bearer <token>

{"notes": "Investigating"}
```

### Resolve Alert

```http
POST /alerts/{alert_id}/resolve
Authorization: Bearer <token>

{"resolution_notes": "Replaced compressor"}
```

## WebSocket

### Connect to Live Data

```javascript
const ws = new WebSocket('ws://localhost:8000/api/ws/live');

// Subscribe to instrument
ws.send(JSON.stringify({
  type: 'subscribe',
  instrument_id: 'uuid'
}));

// Receive messages
ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  
  // Message types: reading, alert, summary
  console.log(message.type, message.data);
};
```

## Error Responses

```json
{
  "detail": "Error message"
}
```

**Status Codes**:
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `500` - Internal Server Error
