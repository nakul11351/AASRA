
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone

from app.models.ambulance import Ambulance
from app.database import ambulances_collection
from app.core.dependencies import require_roles


router = APIRouter(
    prefix="/ambulances",
    tags=["Ambulances"]
)


# --------------------------------------------------
# REGISTER AMBULANCE
# --------------------------------------------------

@router.post("/")
async def register_ambulance(
    ambulance: Ambulance,
    user=Depends(require_roles("ADMIN"))
):
    data = ambulance.model_dump()

    data["status"] = "AVAILABLE"
    data["available"] = True
    data["current_emergency_id"] = None
    data["registered_at"] = datetime.now(timezone.utc)

    try:
        result = await ambulances_collection.insert_one(data)
    except Exception:
        raise HTTPException(
            status_code=409,
            detail="Ambulance registration failed or vehicle already exists"
        )

    return {
        "message": "Ambulance registered successfully",
        "ambulance_id": str(result.inserted_id),
        "status": "AVAILABLE"
    }
# --------------------------------------------------
# GET AVAILABLE AMBULANCES
# --------------------------------------------------

@router.get("/available")
async def available_ambulances(
    user=Depends(require_roles("ADMIN", "DRIVER", "HOSPITAL"))
):

    ambulances = []

    cursor = ambulances_collection.find({
        "status": "AVAILABLE"
    })

    async for ambulance in cursor:

        ambulance["_id"] = str(ambulance["_id"])

        if ambulance.get("current_emergency_id"):
            ambulance["current_emergency_id"] = str(
                ambulance["current_emergency_id"]
            )

        ambulances.append(ambulance)

    return ambulances


# --------------------------------------------------
# GET ALL AMBULANCES
# --------------------------------------------------

@router.get("/")
async def get_all_ambulances(
    user=Depends(require_roles("ADMIN", "DISPATCHER"))
):

    ambulances = []

    async for ambulance in ambulances_collection.find():

        ambulance["_id"] = str(ambulance["_id"])

        if ambulance.get("current_emergency_id"):
            ambulance["current_emergency_id"] = str(
                ambulance["current_emergency_id"]
            )

        ambulances.append(ambulance)

    return ambulances

