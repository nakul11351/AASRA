from fastapi import APIRouter, Depends, HTTPException

from pydantic import BaseModel, Field
from app.services.notification_service import notify_order_assignment
from app.core.dependencies import (
    get_current_user,
    require_roles
)

from app.services.operational_collections import (
    delivery_agents_collection
)

from app.services.delivery_service import (
    create_delivery_order
)

from datetime import datetime, timezone


router = APIRouter(
    prefix="/delivery",
    tags=["Delivery Management"]
)


class DeliveryAgentRequest(BaseModel):

    user_id: str

    name: str

    phone: str

    location: dict

    city: str = "Indore"


class DeliveryOrderRequest(BaseModel):

    request_id: str

    inventory_id: str


@router.post("/agents")
async def register_delivery_agent(

    request: DeliveryAgentRequest,

    user=Depends(
        require_roles("ADMIN", "DISPATCHER")
    )

):

    if not -90 <= request.location.get("latitude", 999) <= 90:

        raise HTTPException(
            status_code=400,
            detail="Invalid latitude"
        )

    if not -180 <= request.location.get("longitude", 999) <= 180:

        raise HTTPException(
            status_code=400,
            detail="Invalid longitude"
        )

    existing = await delivery_agents_collection.find_one({

        "user_id": request.user_id

    })

    if existing:

        raise HTTPException(
            status_code=409,
            detail="Delivery agent already registered"
        )

    document = {

        "user_id": request.user_id,

        "name": request.name,

        "phone": request.phone,

        "location": request.location,

        "city": request.city,

        "status": "AVAILABLE",

        "created_at": datetime.now(timezone.utc)

    }

    result = await delivery_agents_collection.insert_one(
        document
    )

    return {

        "success": True,

        "agent_id": str(result.inserted_id)

    }


@router.post("/orders/assign")
async def assign_delivery_order(

    request: DeliveryOrderRequest,

    user=Depends(
        require_roles("ADMIN", "DISPATCHER")
    )

):

    result = await create_delivery_order(

        request.request_id,

        request.inventory_id

    )

    try:

        await notify_order_assignment(result)

    except Exception:

        # Notification failure should not undo a successful assignment.
        pass

    return result

@router.get("/agents/available")
async def get_available_agents(

    user=Depends(
        require_roles("ADMIN", "DISPATCHER")
    )

):

    agents = await delivery_agents_collection.find({

        "status": "AVAILABLE"

    }).to_list(length=200)

    return {

        "count": len(agents),

        "agents": [

            {

                "id": str(agent["_id"]),

                "name": agent["name"],

                "city": agent["city"],

                "location": agent["location"],

                "status": agent["status"]

            }

            for agent in agents

        ]

    }
