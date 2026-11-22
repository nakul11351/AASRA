from pydantic import BaseModel, Field
from typing import Literal

class Emergency(BaseModel):
    patient_id: str
    emergency_type: str
    severity: Literal[
        "LOW",
        "MEDIUM",
        "HIGH",
        "CRITICAL"
    ]
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    description: str
