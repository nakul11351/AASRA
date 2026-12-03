import logging

from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException

from app.database import (
    emergencies_collection,
    ambulances_collection,
)


logger = logging.getLogger(__name__)


VALID_TRANSITIONS = {
    "PENDING": ["ASSIGNED", "CANCELLED"],
    "ASSIGNED": ["GOING_TO_PATIENT", "CANCELLED"],
    "GOING_TO_PATIENT": ["PATIENT_PICKED", "CANCELLED"],
    "PATIENT_PICKED": ["GOING_TO_HOSPITAL"],
    "GOING_TO_HOSPITAL": ["COMPLETED"],
    "COMPLETED": [],
    "CANCELLED": [],
}


async def release_assigned_ambulance(
    ambulance_id,
    emergency_object_id,
):
    """
    Release ambulance only if it is assigned
    to this particular emergency.
    """

    if not ambulance_id:
        return False

    result = await ambulances_collection.update_one(
        {
            "_id": ambulance_id,
            "status": "ASSIGNED",
            "current_emergency_id": emergency_object_id,
        },
        {
            "$set": {
                "status": "AVAILABLE",
                "available": True,
                "released_at": datetime.now(timezone.utc),
            },
            "$unset": {
                "current_emergency_id": "",
                "assigned_at": "",
            },
        },
    )

    if result.modified_count == 1:
        logger.info(
            "Ambulance %s released from emergency %s",
            str(ambulance_id),
            str(emergency_object_id),
        )
        return True

    logger.error(
        "Could not release ambulance %s from emergency %s",
        str(ambulance_id),
        str(emergency_object_id),
    )

    return False


async def update_emergency_status(
    emergency_id: str,
    new_status: str,
):

    # STEP 1: Validate emergency ID

    if not ObjectId.is_valid(emergency_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid emergency ID",
        )

    emergency_object_id = ObjectId(emergency_id)

    # STEP 2: Normalize status

    new_status = new_status.upper().strip()

    # STEP 3: Fetch emergency

    emergency = await emergencies_collection.find_one(
        {"_id": emergency_object_id}
    )

    if not emergency:
        raise HTTPException(
            status_code=404,
            detail="Emergency not found",
        )

    current_status = emergency.get("status")

    # STEP 4: Validate transition

    allowed = VALID_TRANSITIONS.get(current_status, [])

    if new_status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Invalid transition: "
                f"{current_status} to {new_status}"
            ),
        )

    now = datetime.now(timezone.utc)

    # STEP 5: Update emergency conditionally

    result = await emergencies_collection.update_one(
        {
            "_id": emergency_object_id,
            "status": current_status,
        },
        {
            "$set": {
                "status": new_status,
                "status_updated_at": now,
            },
        },
    )

    if result.modified_count != 1:
        raise HTTPException(
            status_code=409,
            detail=(
                "Emergency status changed. "
                "Please refresh and try again."
            ),
        )

    # STEP 6: Release ambulance after completion/cancellation

    ambulance_released = False

    if new_status in ("COMPLETED", "CANCELLED"):

        ambulance_id = emergency.get("ambulance_id")

        if ambulance_id:
            try:
                ambulance_released = await release_assigned_ambulance(
                    ambulance_id,
                    emergency_object_id,
                )

            except Exception:
                logger.exception(
                    "Ambulance release failed for emergency %s",
                    emergency_id,
                )

    # STEP 7: Return result

    return {
        "message": "Emergency status updated successfully",
        "emergency_id": emergency_id,
        "previous_status": current_status,
        "current_status": new_status,
        "ambulance_released": ambulance_released,
    }
