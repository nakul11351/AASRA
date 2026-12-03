
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from bson import ObjectId

from app.core.dependencies import require_roles
from app.database import (
    ambulances_collection,
    emergencies_collection,
)
from app.routes.emergencies import serialize_mongo_document


router = APIRouter(
    prefix="/driver",
    tags=["Driver Dashboard"]
)


class DriverStatusUpdate(BaseModel):
    new_status: str


# --------------------------------------------------
# GET DRIVER'S CURRENT ASSIGNMENT
# --------------------------------------------------

@router.get("/my-assignment")
async def get_my_assignment(
    user=Depends(require_roles("DRIVER"))
):

    ambulance = await ambulances_collection.find_one({
        "driver_user_id": user["user_id"]
    })

    if not ambulance:
        raise HTTPException(
            status_code=404,
            detail="No ambulance is linked to your account"
        )

    emergency_id = ambulance.get("current_emergency_id")

    if not emergency_id:
        return {
            "message": "No active assignment",
            "assignment": None
        }

    emergency = await emergencies_collection.find_one({
        "_id": emergency_id,
        "ambulance_id": ambulance["_id"]
    })

    if not emergency:
        raise HTTPException(
            status_code=404,
            detail="Assigned emergency not found"
        )

    return {
        "ambulance": serialize_mongo_document(ambulance),
        "assignment": serialize_mongo_document(emergency)
    }


# --------------------------------------------------
# ACCEPT ASSIGNMENT
# --------------------------------------------------

@router.post("/my-assignment/accept")
async def accept_assignment(
    user=Depends(require_roles("DRIVER"))
):

    ambulance = await ambulances_collection.find_one({
        "driver_user_id": user["user_id"],
        "status": "ASSIGNED"
    })

    if not ambulance:
        raise HTTPException(
            status_code=404,
            detail="No assigned ambulance found"
        )

    emergency_id = ambulance.get("current_emergency_id")

    if not emergency_id:
        raise HTTPException(
            status_code=404,
            detail="No active emergency assigned"
        )

    now = datetime.now(timezone.utc)

    result = await emergencies_collection.update_one(
        {
            "_id": emergency_id,
            "ambulance_id": ambulance["_id"],
            "status": "ASSIGNED",
            "driver_accepted_at": {"$exists": False}
        },
        {
            "$set": {
                "driver_accepted_at": now,
                "driver_acceptance_status": "ACCEPTED"
            }
        }
    )

    if result.modified_count != 1:
        raise HTTPException(
            status_code=409,
            detail="Assignment already accepted or no longer available"
        )

    return {
        "message": "Assignment accepted successfully",
        "acceptance_status": "ACCEPTED"
    }


# --------------------------------------------------
# UPDATE EMERGENCY STATUS
# --------------------------------------------------

@router.patch("/my-assignment/status")
async def update_driver_status(
    request: DriverStatusUpdate,
    user=Depends(require_roles("DRIVER"))
):

    allowed_statuses = {
        "GOING_TO_PATIENT",
        "PATIENT_PICKED",
        "GOING_TO_HOSPITAL"
    }

    new_status = request.new_status.upper().strip()

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid driver status"
        )

    ambulance = await ambulances_collection.find_one({
        "driver_user_id": user["user_id"],
        "status": "ASSIGNED"
    })

    if not ambulance:
        raise HTTPException(
            status_code=404,
            detail="No assigned ambulance found"
        )

    emergency_id = ambulance.get("current_emergency_id")

    if not emergency_id:
        raise HTTPException(
            status_code=404,
            detail="No active emergency found"
        )

    now = datetime.now(timezone.utc)

    result = await emergencies_collection.update_one(
        {
            "_id": emergency_id,
            "ambulance_id": ambulance["_id"],
            "status": {
                "GOING_TO_PATIENT": "ASSIGNED",
                "PATIENT_PICKED": "GOING_TO_PATIENT",
                "GOING_TO_HOSPITAL": "PATIENT_PICKED"
            }[new_status],
            "driver_acceptance_status": "ACCEPTED"
        },
        {
            "$set": {
                "status": new_status,
                "status_updated_at": now
            }
        }
    )

    if result.modified_count != 1:
        raise HTTPException(
            status_code=409,
            detail="Invalid status transition or assignment not accepted"
        )

    return {
        "message": "Emergency status updated",
        "current_status": new_status
    }

