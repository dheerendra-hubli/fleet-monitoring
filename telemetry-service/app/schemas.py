from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TelemetryIn(BaseModel):
    vehicle_vin: str
    ts: Optional[datetime] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    speed: Optional[float] = None
    engine_temp: Optional[float] = None
    fuel_level: Optional[float] = None

class TelemetryOut(TelemetryIn):
    id: str
    vehicle_id: str
