from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from datetime import datetime, timezone

from app.models.emergency import Emergency
from app.database import emergencies_collection
from app.services.priority_service import calculate_priority
from app.services.emergency_service import update_emergency_status
from app.core.dependencies import get_current_user, require_roles


router = APIRouter(
    prefix="/emergencies",
    tags=["Emergencies"]
)


async def log_emergency_creation(emergency_id: str):

    print(f"Emergency created: {emergency_id}")


@router.post("/")
async def create_emergency(
    emergency: Emergency,
    background_tasks: BackgroundTasks,
    user=Depends(get_current_user)
):

    data = emergency.model_dump()

    data["priority"] = calculate_priority(
        emergency.severity
    )

    data["status"] = "PENDING"

    data["created_by"] = user["user_id"]

    data["created_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    result = await emergencies_collection.insert_one(data)

    emergency_id = str(result.inserted_id)

    background_tasks.add_task(
        log_emergency_creation,
        emergency_id
    )

    return {
        "message": "Emergency created",
        "emergency_id": emergency_id,
        "priority": data["priority"],
        "status": data["status"]
    }


@router.get("/")
async def get_emergencies(
    user=Depends(get_current_user)
):

    emergencies = []

    async for emergency in emergencies_collection.find().sort(
        [("priority", 1), ("created_at", 1)]
    ):

        emergency["_id"] = str(emergency["_id"])
        emergencies.append(emergency)

    return emergencies


@router.patch("/{emergency_id}/status")
async def change_status(
    emergency_id: str,
    new_status: str,
    user=Depends(require_roles("ADMIN", "DRIVER", "HOSPITAL"))
):

    return await update_emergency_status(
        emergency_id,
        new_status.upper()
    )
