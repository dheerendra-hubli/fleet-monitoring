from .models import Telemetry
from uuid import uuid4
from datetime import datetime

def create_telemetry(db, telemetry_in, vehicle_id):
    t = Telemetry(id=str(uuid4()),
                  vehicle_id=vehicle_id,
                  ts=telemetry_in.ts or datetime.utcnow(),
                  latitude=telemetry_in.latitude,
                  longitude=telemetry_in.longitude,
                  speed=telemetry_in.speed,
                  engine_temp=telemetry_in.engine_temp,
                  fuel_level=telemetry_in.fuel_level)
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

def list_telemetry_for_vehicle(db, vehicle_id, limit=100):
    return db.query(Telemetry).filter(Telemetry.vehicle_id == vehicle_id).order_by(Telemetry.ts.desc()).limit(limit).all()
