from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException, status

from app.database import emergencies_collection


VALID_TRANSITIONS = {
    "PENDING": ["ASSIGNED", "CANCELLED"],
    "ASSIGNED": ["GOING_TO_PATIENT", "CANCELLED"],
    "GOING_TO_PATIENT": ["PATIENT_PICKED", "CANCELLED"],
    "PATIENT_PICKED": ["GOING_TO_HOSPITAL"],
    "GOING_TO_HOSPITAL": ["COMPLETED"],
    "COMPLETED": [],
    "CANCELLED": []
}


async def update_emergency_status(
    emergency_id: str,
    new_status: str
):

    # Validate MongoDB ObjectId
    if not ObjectId.is_valid(emergency_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid emergency ID"
        )

    emergency_object_id = ObjectId(emergency_id)

    # Find emergency
    emergency = await emergencies_collection.find_one(
        {"_id": emergency_object_id}
    )

    if not emergency:
        raise HTTPException(
            status_code=404,
            detail="Emergency not found"
        )

    current_status = emergency.get("status")

    # Validate transition
    allowed = VALID_TRANSITIONS.get(current_status, [])

    if new_status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid transition: {current_status} to {new_status}"
        )

    # Update only if status has not changed since it was read.
    result = await emergencies_collection.update_one(
        {
            "_id": emergency_object_id,
            "status": current_status
        },
        {
            "$set": {
                "status": new_status,
                "status_updated_at": datetime.now(timezone.utc)
            }
        }
    )

    # Detect concurrent updates
    if result.modified_count != 1:
        raise HTTPException(
            status_code=409,
            detail="Emergency status changed. Please refresh and try again."
        )

    return {
        "message": "Emergency status updated successfully",
        "emergency_id": emergency_id,
        "previous_status": current_status,
        "current_status": new_status
    }
