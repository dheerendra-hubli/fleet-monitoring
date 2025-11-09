from .models import Vehicle
from uuid import uuid4

def create_vehicle(db, vehicle_in):
    v = Vehicle(id=str(uuid4()), vin=vehicle_in.vin, make=vehicle_in.make,
                model=vehicle_in.model, year=vehicle_in.year, owner=vehicle_in.owner)
    db.add(v)
    db.commit()
    db.refresh(v)
    return v

def get_vehicle(db, vid):
    return db.query(Vehicle).filter(Vehicle.id == vid).first()

def get_vehicle_by_vin(db, vin):
    return db.query(Vehicle).filter(Vehicle.vin == vin).first()

def list_vehicles(db, limit=100):
    return db.query(Vehicle).limit(limit).all()
