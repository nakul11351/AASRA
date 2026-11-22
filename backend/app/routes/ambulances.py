from fastapi import APIRouter, Depends, HTTPException

from app.models.ambulance import Ambulance
from app.database import ambulances_collection
from app.core.dependencies import require_roles


router = APIRouter(
    prefix="/ambulances",
    tags=["Ambulances"]
)


@router.post("/")
async def register_ambulance(
    ambulance: Ambulance,
    user=Depends(require_roles("ADMIN", "DRIVER"))
):

    data = ambulance.model_dump()

    try:

        result = await ambulances_collection.insert_one(data)

    except Exception:

        raise HTTPException(
            status_code=409,
            detail="Ambulance registration failed or vehicle already exists"
        )

    return {
        "message": "Ambulance registered",
        "ambulance_id": str(result.inserted_id)
    }


@router.get("/available")
async def available_ambulances(
    user=Depends(require_roles("ADMIN", "DRIVER", "HOSPITAL"))
):

    ambulances = []

    async for ambulance in ambulances_collection.find(
        {"available": True}
    ):

        ambulance["_id"] = str(ambulance["_id"])
        ambulances.append(ambulance)

    return ambulances
