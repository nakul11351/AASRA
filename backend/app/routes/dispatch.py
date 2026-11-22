from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.dependencies import require_roles
from app.services.ambulance_allocator import allocate_ambulance
from app.services.notification_service import (
    notify_emergency_assignment
)

router = APIRouter(
    prefix="/dispatch",
    tags=["Ambulance Dispatch"]
)


class DispatchRequest(BaseModel):

    emergency_id: str = Field(
        min_length=24,
        max_length=24
    )


@router.post("/allocate")
async def dispatch_ambulance(
    request: DispatchRequest,
    user=Depends(require_roles("ADMIN", "DISPATCHER"))
):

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
