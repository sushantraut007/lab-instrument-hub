"""
WebSocket API
=============

Real-time data streaming via WebSocket.
"""

import asyncio
import json
from typing import List, Dict, Any
from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from ..database import SessionLocal
from ..models.instrument import Instrument, InstrumentStatus
from ..models.reading import InstrumentReading
from ..models.alert import Alert, AlertStatus, AlertSeverity
from ..services.instrument_service import InstrumentService

router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections."""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.instrument_subscriptions: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        # Remove from all subscriptions
        for subs in self.instrument_subscriptions.values():
            if websocket in subs:
                subs.remove(websocket)
    
    def subscribe_to_instrument(self, websocket: WebSocket, instrument_id: str):
        if instrument_id not in self.instrument_subscriptions:
            self.instrument_subscriptions[instrument_id] = []
        if websocket not in self.instrument_subscriptions[instrument_id]:
            self.instrument_subscriptions[instrument_id].append(websocket)
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast to all connections."""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass
    
    async def send_to_instrument_subscribers(self, instrument_id: str, message: Dict[str, Any]):
        """Send to subscribers of a specific instrument."""
        if instrument_id in self.instrument_subscriptions:
            for connection in self.instrument_subscriptions[instrument_id]:
                try:
                    await connection.send_json(message)
                except:
                    pass


manager = ConnectionManager()


@router.websocket("/live")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time data.
    
    Messages:
    - subscribe: {"type": "subscribe", "instrument_id": "..."}
    - unsubscribe: {"type": "unsubscribe", "instrument_id": "..."}
    
    Server sends:
    - reading: {"type": "reading", "data": {...}}
    - alert: {"type": "alert", "data": {...}}
    - status: {"type": "status", "data": {...}}
    """
    await manager.connect(websocket)
    
    # Start background task for sending simulated data
    send_task = asyncio.create_task(send_live_data(websocket))
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "subscribe":
                instrument_id = message.get("instrument_id")
                if instrument_id:
                    manager.subscribe_to_instrument(websocket, instrument_id)
                    await websocket.send_json({
                        "type": "subscribed",
                        "instrument_id": instrument_id
                    })
            
            elif message.get("type") == "unsubscribe":
                instrument_id = message.get("instrument_id")
                if instrument_id in manager.instrument_subscriptions:
                    if websocket in manager.instrument_subscriptions[instrument_id]:
                        manager.instrument_subscriptions[instrument_id].remove(websocket)
    
    except WebSocketDisconnect:
        send_task.cancel()
        manager.disconnect(websocket)
    except Exception:
        send_task.cancel()
        manager.disconnect(websocket)


async def send_live_data(websocket: WebSocket):
    """Send live data to connected client."""
    db = SessionLocal()
    service = InstrumentService(db)
    
    try:
        while True:
            # Get all active instruments
            instruments = db.query(Instrument).filter(
                Instrument.is_active == True,
                Instrument.status.in_([InstrumentStatus.RUNNING, InstrumentStatus.ONLINE])
            ).all()
            
            for instrument in instruments:
                # Generate reading from simulator
                reading_data = service.get_reading(instrument)
                
                if reading_data:
                    # Save to database
                    reading = InstrumentReading(
                        instrument_id=instrument.id,
                        timestamp=datetime.utcnow(),
                        reading_type=reading_data.get("reading_type", "unknown"),
                        value=reading_data.get("value"),
                        unit=reading_data.get("unit"),
                        data=reading_data.get("data"),
                    )
                    db.add(reading)
                    instrument.last_reading_at = reading.timestamp
                    
                    # Check thresholds and create alerts
                    alert_data = service.check_thresholds(instrument, reading_data)
                    if alert_data:
                        alert = Alert(
                            instrument_id=instrument.id,
                            severity=AlertSeverity[alert_data["severity"].upper()],
                            alert_type="threshold",
                            title=alert_data["title"],
                            message=alert_data["message"],
                            data=alert_data.get("data"),
                        )
                        db.add(alert)
                        
                        # Send alert to subscribers
                        await manager.send_to_instrument_subscribers(
                            str(instrument.id),
                            {
                                "type": "alert",
                                "instrument_id": str(instrument.id),
                                "instrument_name": instrument.name,
                                "data": alert_data
                            }
                        )
                    
                    db.commit()
                    
                    # Send reading to subscribers
                    await manager.send_to_instrument_subscribers(
                        str(instrument.id),
                        {
                            "type": "reading",
                            "instrument_id": str(instrument.id),
                            "instrument_name": instrument.name,
                            "data": reading_data
                        }
                    )
            
            # Send summary to all connections
            summary = service.get_dashboard_summary()
            await manager.broadcast({
                "type": "summary",
                "data": summary
            })
            
            await asyncio.sleep(5)  # Update every 5 seconds
    
    except asyncio.CancelledError:
        pass
    finally:
        db.close()
