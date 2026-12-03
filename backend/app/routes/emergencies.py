from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from datetime import datetime, timezone
from bson import ObjectId

from app.models.emergency import Emergency
from app.database import emergencies_collection
from app.services.priority_service import calculate_priority
from app.services.emergency_service import update_emergency_status
from app.core.dependencies import get_current_user, require_roles


router = APIRouter(
    prefix="/emergencies",
    tags=["Emergencies"]
)


# --------------------------------------------------
# MONGODB SERIALIZER
# --------------------------------------------------

def serialize_mongo_document(document):
    """
    Recursively convert MongoDB ObjectIds and datetimes
    into JSON-compatible values.
    """

    if isinstance(document, ObjectId):
        return str(document)

    if isinstance(document, datetime):
        return document.isoformat()

    if isinstance(document, dict):
        return {
            key: serialize_mongo_document(value)
            for key, value in document.items()
        }

    if isinstance(document, list):
        return [
            serialize_mongo_document(item)
            for item in document
        ]

    if isinstance(document, tuple):
        return [
            serialize_mongo_document(item)
            for item in document
        ]

    return document


# --------------------------------------------------
# BACKGROUND TASK
# --------------------------------------------------

async def log_emergency_creation(emergency_id: str):
    print(f"Emergency created: {emergency_id}")


# --------------------------------------------------
# CREATE EMERGENCY
# --------------------------------------------------

@router.post("/")
async def create_emergency(
    emergency: Emergency,
    background_tasks: BackgroundTasks,
    user=Depends(get_current_user)
):

    patient_id = user["user_id"]

    data = emergency.model_dump()

    # Assign patient identity from JWT
    data["patient_id"] = patient_id
    data["created_by"] = patient_id

    # Calculate emergency priority
    data["priority"] = calculate_priority(
        emergency.severity
    )

    # Initial emergency status
    data["status"] = "PENDING"

    data["created_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    # Save emergency
    result = await emergencies_collection.insert_one(data)

    emergency_id = str(result.inserted_id)

    # Background logging
    background_tasks.add_task(
        log_emergency_creation,
        emergency_id
    )

    return {
        "message": "Emergency created successfully",
        "emergency_id": emergency_id,
        "priority": data["priority"],
        "status": data["status"]
    }


# --------------------------------------------------
# GET PATIENT'S OWN EMERGENCIES
# --------------------------------------------------

@router.get("/my")
async def get_my_emergencies(
    user=Depends(get_current_user)
):

    patient_id = user["user_id"]

    emergencies = []

    cursor = emergencies_collection.find(
        {
            "patient_id": patient_id
        }
    ).sort(
        "created_at",
        -1
    )

    async for emergency in cursor:

        emergencies.append(
            serialize_mongo_document(emergency)
        )

    return emergencies


# --------------------------------------------------
# GET ALL EMERGENCIES
# --------------------------------------------------

@router.get("/")
async def get_emergencies(
    user=Depends(require_roles("ADMIN", "DISPATCHER"))
):

    emergencies = []

    cursor = emergencies_collection.find().sort(
        [
            ("priority", 1),
            ("created_at", 1)
        ]
    )

    async for emergency in cursor:

        emergencies.append(
            serialize_mongo_document(emergency)
        )

    return emergencies


# --------------------------------------------------
# GET EMERGENCY BY ID
# --------------------------------------------------

@router.get("/{emergency_id}")
async def get_emergency(
    emergency_id: str,
    user=Depends(get_current_user)
):

    # Validate MongoDB ObjectId
    if not ObjectId.is_valid(emergency_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid emergency ID"
        )

    emergency = await emergencies_collection.find_one(
        {
            "_id": ObjectId(emergency_id)
        }
    )

    if not emergency:
        raise HTTPException(
            status_code=404,
            detail="Emergency not found"
        )

    # Patients can only access their own emergencies
    if (
        user.get("role") == "PATIENT"
        and emergency.get("patient_id") != user["user_id"]
    ):
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return serialize_mongo_document(emergency)


# --------------------------------------------------
# UPDATE EMERGENCY STATUS
# --------------------------------------------------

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
