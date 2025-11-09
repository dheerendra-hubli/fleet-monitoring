from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base
from . import crud, schemas
import os

DB_URL = os.getenv("VEHICLE_DB_URL", "postgresql://postgres:postgres@vehicle-db:5432/vehicles")
TELEMETRY_API_URL = os.getenv("TELEMETRY_API_URL", "http://telemetry-service:8001")


engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Vehicle Service")

@app.post("/vehicles", response_model=schemas.VehicleOut)
def create_vehicle(v_in: schemas.VehicleCreate):
    db = SessionLocal()
    try:
        existing = crud.get_vehicle_by_vin(db, v_in.vin)
        if existing:
            raise HTTPException(status_code=400, detail="VIN already exists")
        v = crud.create_vehicle(db, v_in)
        return v
    finally:
        db.close()

@app.get("/vehicles/{vehicle_id}", response_model=schemas.VehicleOut)
def get_vehicle(vehicle_id: str):
    db = SessionLocal()
    try:
        v = crud.get_vehicle(db, vehicle_id)
        if not v:
            raise HTTPException(status_code=404, detail="Vehicle not found")
        return v
    finally:
        db.close()

@app.get("/vehicles")
def list_vehicles(limit: int = 100):
    db = SessionLocal()
    try:
        return crud.list_vehicles(db, limit=limit)
    finally:
        db.close()
