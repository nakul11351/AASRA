
from pydantic import BaseModel, Field
from typing import Optional


class Ambulance(BaseModel):
    vehicle_number: str
    driver_name: str

    # MongoDB user ID of the assigned driver
    driver_user_id: Optional[str] = None

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    available: bool = True
    workload: int = Field(default=0, ge=0)

