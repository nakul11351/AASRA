from pydantic import BaseModel, Field

class Patient(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    age: int = Field(gt=0, lt=120)
    phone: str = Field(min_length=10, max_length=15)
    blood_group: str | None = None
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
