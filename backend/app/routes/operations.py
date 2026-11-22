from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException

from app.core.dependencies import get_current_user
from app.database import (
    emergencies_collection,
    ambulances_collection
)


router = APIRouter(
    prefix="/operations",
    tags=["Emergency Operations"]
)


@router.get("/emergency/{emergency_id}")
async def emergency_details(
    emergency_id: str,
    user=Depends(get_current_user)
):

    if not ObjectId.is_valid(emergency_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid emergency ID"
        )

    emergency = await emergencies_collection.find_one({
        "_id": ObjectId(emergency_id)
    })

    if not emergency:
        raise HTTPException(
            status_code=404,
            detail="Emergency not found"
        )

    ambulance_data = None

    ambulance_id = emergency.get("ambulance_id")

    if ambulance_id and ObjectId.is_valid(ambulance_id):

        ambulance = await ambulances_collection.find_one({
            "_id": ObjectId(ambulance_id)
        })

        if ambulance:

            ambulance_data = {
                "ambulance_id": str(ambulance["_id"]),
                "status": ambulance.get("status"),
                "location": ambulance.get("location")
            }

    return {
        "success": True,
        "emergency": {
            "id": str(emergency["_id"]),
            "status": emergency.get("status"),
            "priority": emergency.get("priority"),
            "ambulance_id": ambulance_id,
            "estimated_distance_km": emergency.get(
                "estimated_distance_km"
            ),
            "estimated_arrival_minutes": emergency.get(
                "estimated_arrival_minutes"
            )
        },
        "ambulance": ambulance_data
    }
