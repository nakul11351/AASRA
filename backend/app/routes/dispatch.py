
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.dependencies import require_roles
from app.database import emergencies_collection, ambulances_collection
from app.services.ambulance_allocator import allocate_ambulance
from app.services.notification_service import notify_emergency_assignment

router = APIRouter(
    prefix="/dispatch",
    tags=["Ambulance Dispatch"]
)


class DispatchRequest(BaseModel):
    emergency_id: str = Field(min_length=24, max_length=24)
    ambulance_id: str = Field(min_length=24, max_length=24)


class AutoDispatchRequest(BaseModel):
    emergency_id: str = Field(min_length=24, max_length=24)


@router.post("/assign")
async def manually_assign_ambulance(
    request: DispatchRequest,
    user=Depends(require_roles("ADMIN", "DISPATCHER"))
):
    # 1. Validate MongoDB IDs.
    if not ObjectId.is_valid(request.emergency_id):
        raise HTTPException(400, "Invalid emergency ID")

    if not ObjectId.is_valid(request.ambulance_id):
        raise HTTPException(400, "Invalid ambulance ID")

    emergency_id = ObjectId(request.emergency_id)
    ambulance_id = ObjectId(request.ambulance_id)

    # 2. Check emergency.
    emergency = await emergencies_collection.find_one({
        "_id": emergency_id
    })

    if not emergency:
        raise HTTPException(404, "Emergency not found")

    if emergency.get("status") != "PENDING":
        raise HTTPException(
            409,
            "Only pending emergencies can be assigned"
        )

    # 3. Check ambulance.
    ambulance = await ambulances_collection.find_one({
        "_id": ambulance_id
    })

    if not ambulance:
        raise HTTPException(404, "Ambulance not found")

    if ambulance.get("status") != "AVAILABLE":
        raise HTTPException(
            409,
            "Selected ambulance is not available"
        )

    now = datetime.now(timezone.utc)

    # 4. Atomically reserve the ambulance.
    reservation = await ambulances_collection.update_one(
        {
            "_id": ambulance_id,
            "status": "AVAILABLE"
        },
        {
            "$set": {
                "status": "ASSIGNED",
                "available": False,
                "current_emergency_id": emergency_id,
                "assigned_at": now
            }
        }
    )

    if reservation.modified_count != 1:
        raise HTTPException(
            409,
            "Ambulance was assigned to another emergency. Refresh and retry."
        )

    # 5. Assign ambulance to emergency.
    try:
        assignment = await emergencies_collection.update_one(
            {
                "_id": emergency_id,
                "status": "PENDING"
            },
            {
                "$set": {
                    "status": "ASSIGNED",
                    "ambulance_id": ambulance_id,
                    "assigned_at": now,
                    "status_updated_at": now,
                    "dispatch_method": "MANUAL",
                    "assigned_by": user.get("user_id")
                }
            }
        )

        if assignment.modified_count != 1:
            raise HTTPException(
                409,
                "Emergency was already assigned or updated. Refresh and retry."
            )

    except Exception:
        # 6. Roll back ambulance reservation if assignment fails.
        await ambulances_collection.update_one(
            {
                "_id": ambulance_id,
                "status": "ASSIGNED",
                "current_emergency_id": emergency_id
            },
            {
                "$set": {
                    "status": "AVAILABLE",
                    "available": True
                },
                "$unset": {
                    "current_emergency_id": "",
                    "assigned_at": ""
                }
            }
        )
        raise

    result = {
        "message": "Ambulance assigned successfully",
        "emergency_id": request.emergency_id,
        "ambulance_id": request.ambulance_id,
        "vehicle_number": ambulance.get("vehicle_number"),
        "driver_name": ambulance.get("driver_name"),
        "previous_status": "PENDING",
        "current_status": "ASSIGNED",
        "dispatch_method": "MANUAL"
    }

    # 7. Send notification without undoing a successful assignment.
    try:
        await notify_emergency_assignment(
            request.emergency_id,
            result
        )
    except Exception:
        pass

    return result


# Keep automatic allocation for future use.
@router.post("/allocate")
async def dispatch_ambulance(
    request: AutoDispatchRequest,
    user=Depends(require_roles("ADMIN", "DISPATCHER"))
):
    if not ObjectId.is_valid(request.emergency_id):
        raise HTTPException(400, "Invalid emergency ID")

    result = await allocate_ambulance(
        emergency_id=request.emergency_id
    )

    try:
        await notify_emergency_assignment(
            request.emergency_id,
            result
        )
    except Exception:
        pass

    return result

