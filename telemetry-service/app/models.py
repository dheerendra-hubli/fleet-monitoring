from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, String, Integer, Float, TIMESTAMP
from sqlalchemy import text

Base = declarative_base()

class Telemetry(Base):
    __tablename__ = "telemetry"
    id = Column(String, primary_key=True)  # uuid string
    vehicle_id = Column(String, index=True, nullable=False)
    ts = Column(TIMESTAMP, server_default=text('now()'), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    speed = Column(Float, nullable=True)
    engine_temp = Column(Float, nullable=True)
    fuel_level = Column(Float, nullable=True)
