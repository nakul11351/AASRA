from pydantic import BaseModel, Field

class Ambulance(BaseModel):
    vehicle_number: str
    driver_name: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    available: bool = True
    workload: int = Field(default=0, ge=0)
