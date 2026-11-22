from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.dependencies import get_current_user
from app.database import emergencies_collection
from app.services.osm_service import get_road_route


router = APIRouter(
    prefix="/blood-banks",
    tags=["Blood Bank Management"]
)

blood_banks_collection = emergencies_collection.database["blood_banks"]


class BloodBankCreate(BaseModel):

    name: str

    blood_group: str

    available_units: int = Field(ge=0)

    latitude: float = Field(ge=-90, le=90)

    longitude: float = Field(ge=-180, le=180)

    contact: str = ""


class BloodBankSearch(BaseModel):

    blood_group: str

    latitude: float = Field(ge=-90, le=90)

    longitude: float = Field(ge=-180, le=180)


@router.post("/add")
async def add_blood_bank(
    request: BloodBankCreate,
    user=Depends(get_current_user)
):

    if user.get("role") not in ["ADMIN", "HOSPITAL"]:
        raise HTTPException(
            status_code=403,
            detail="Only administrators and hospitals can add blood banks"
        )

    blood_bank = {
        "name": request.name,
        "blood_group": request.blood_group.upper(),
        "available_units": request.available_units,
        "location": {
            "latitude": request.latitude,
            "longitude": request.longitude
        },
        "contact": request.contact
    }

    result = await blood_banks_collection.insert_one(blood_bank)

    return {
        "success": True,
        "blood_bank_id": str(result.inserted_id)
    }


@router.post("/search")
async def search_blood_banks(
    request: BloodBankSearch,
    user=Depends(get_current_user)
):

    blood_banks = await blood_banks_collection.find({
        "blood_group": request.blood_group.upper(),
        "available_units": {"$gt": 0}
    }).to_list(length=200)

    results = []

    for bank in blood_banks:

        location = bank.get("location", {})

        try:
            bank_lat = float(location["latitude"])
            bank_lon = float(location["longitude"])

            if not (
                -90 <= bank_lat <= 90
                and -180 <= bank_lon <= 180
            ):
                continue

            route = await get_road_route(
                origin_latitude=request.latitude,
                origin_longitude=request.longitude,
                destination_latitude=bank_lat,
                destination_longitude=bank_lon
            )

            results.append({
                "id": str(bank["_id"]),
                "name": bank["name"],
                "blood_group": bank["blood_group"],
                "available_units": bank["available_units"],
                "contact": bank.get("contact", ""),
                "distance_km": route["distance_km"],
                "estimated_travel_minutes": route["duration_minutes"]
            })

        except (KeyError, TypeError, ValueError, RuntimeError):
            continue

    results.sort(
        key=lambda bank: bank["estimated_travel_minutes"]
    )

    return {
        "success": True,
        "blood_group": request.blood_group.upper(),
        "total_blood_banks": len(results),
        "blood_banks": results
    }
