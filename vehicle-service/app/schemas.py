from pydantic import BaseModel
from typing import Optional

class VehicleCreate(BaseModel):
    vin: str
    make: Optional[str]
    model: Optional[str]
    year: Optional[int]
    owner: Optional[str]

class VehicleOut(VehicleCreate):
    id: str
