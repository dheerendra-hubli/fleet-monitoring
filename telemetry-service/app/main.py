from fastapi import FastAPI, HTTPException, BackgroundTasks
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base
from . import crud, schemas, events
import os
import requests

DB_URL = os.getenv("TELEMETRY_DB_URL", "postgresql://postgres:postgres@telemetry-db:5432/telemetry")
VEHICLE_SERVICE_URL = os.getenv("VEHICLE_SERVICE_URL", "http://vehicle-service:8000")

engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Telemetry Service")

@app.post("/telemetry", response_model=schemas.TelemetryOut)
def ingest_telemetry(t_in: schemas.TelemetryIn, background_tasks: BackgroundTasks):

    try:
        # Prefer dedicated endpoint if available
        resp = requests.get(f"{VEHICLE_SERVICE_URL}/vehicles")
        if resp.status_code != 200:
            raise Exception("Vehicle service not available")
        vehicles = resp.json()
        match = next((v for v in vehicles if v.get("vin") == t_in.vehicle_vin), None)
        if not match:
            raise HTTPException(status_code=400, detail="Vehicle VIN not registered")
        vehicle_id = match["id"]
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Vehicle service unavailable: {e}")

    db = SessionLocal()
    try:
        t = crud.create_telemetry(db, t_in, vehicle_id)
        # publish event in background to avoid blocking client
        payload = {
            "event": "TelemetryReceived",
            "vehicle_id": vehicle_id,
            "vehicle_vin": t_in.vehicle_vin,
            "ts": t.ts.isoformat(),
            "latitude": t.latitude,
            "longitude": t.longitude,
            "speed": t.speed,
            "engine_temp": t.engine_temp,
            "fuel_level": t.fuel_level
        }
        background_tasks.add_task(events.publish_telemetry_event, payload)
        return {
            "id": t.id,
            "vehicle_id": t.vehicle_id,
            "vehicle_vin": t_in.vehicle_vin,
            "ts": t.ts,
            "latitude": t.latitude,
            "longitude": t.longitude,
            "speed": t.speed,
            "engine_temp": t.engine_temp,
            "fuel_level": t.fuel_level
        }
    finally:
        db.close()

@app.get("/telemetry/{vehicle_id}")
def get_telemetry(vehicle_id: str, limit: int = 100):
    db = SessionLocal()
    try:
        rows = crud.list_telemetry_for_vehicle(db, vehicle_id, limit=limit)
        result = []
        for r in rows:
            result.append({
                "id": r.id,
                "vehicle_id": r.vehicle_id,
                "ts": r.ts,
                "latitude": r.latitude,
                "longitude": r.longitude,
                "speed": r.speed,
                "engine_temp": r.engine_temp,
                "fuel_level": r.fuel_level
            })
        return result
    finally:
        db.close()
