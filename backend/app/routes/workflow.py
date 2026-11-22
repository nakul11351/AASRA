from datetime import datetime, timezone

from bson import ObjectId

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from pydantic import BaseModel

from app.core.dependencies import (
    get_current_user,
    require_roles
)

from app.services.logistics_service import get_user_id

from app.services.operational_collections import (
    delivery_orders_collection,
    delivery_agents_collection,
    medical_requests_collection,
    audit_logs_collection
)

from app.services.notification_service import notify_user

from pymongo import ReturnDocument


router = APIRouter(
    prefix="/workflow",
    tags=["AASRA Workflow Integration"]
)


ALLOWED_TRANSITIONS = {

    "ASSIGNED": [
        "PICKED_UP",
        "CANCELLED"
    ],

    "PICKED_UP": [
        "IN_TRANSIT"
    ],

    "IN_TRANSIT": [
        "DELIVERED"
    ],

    "DELIVERED": [],

    "CANCELLED": []

}


class DeliveryStatusRequest(BaseModel):

    status: str


def get_roles(user):

    if isinstance(user, dict):

        roles = user.get("roles") or [
            user.get("role", "")
        ]

    else:

        roles = getattr(user, "roles", None) or [
            getattr(user, "role", "")
        ]

    if isinstance(roles, str):

        roles = [roles]

    return [
        str(role).upper()
        for role in roles
    ]


@router.get("/delivery-orders/{order_id}")
async def get_delivery_order(

    order_id: str,

    user=Depends(get_current_user)

):

    if not ObjectId.is_valid(order_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid order ID"
        )

    order = await delivery_orders_collection.find_one({

        "_id": ObjectId(order_id)

    })

    if not order:

        raise HTTPException(
            status_code=404,
            detail="Delivery order not found"
        )

    user_id = get_user_id(user)

    roles = get_roles(user)

    allowed = (

        user_id == str(order["requested_by"])

        or "ADMIN" in roles

        or "DISPATCHER" in roles

    )

    if not allowed:

        agent = await delivery_agents_collection.find_one({

            "_id": order["delivery_agent_id"]

        })

        allowed = (
            agent is not None
            and str(agent.get("user_id")) == user_id
        )

    if not allowed:

        raise HTTPException(
            status_code=403,
            detail="Not authorized to view this order"
        )

    return {

        "success": True,

        "order": {

            "id": str(order["_id"]),

            "medicine_name": order["medicine_name"],

            "quantity": order["quantity"],

            "status": order["status"],

            "delivery_eta_minutes": (
                order["estimated_total_minutes"]
            ),

            "distance_km": order["distance_km"],

            "route_geometry": order["route_geometry"]

        }

    }


@router.patch("/delivery-orders/{order_id}/status")
async def update_delivery_status(

    order_id: str,

    request: DeliveryStatusRequest,

    user=Depends(get_current_user)

):

    if not ObjectId.is_valid(order_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid order ID"
        )

    new_status = request.status.upper()

    order = await delivery_orders_collection.find_one({

        "_id": ObjectId(order_id)

    })

    if not order:

        raise HTTPException(
            status_code=404,
            detail="Delivery order not found"
        )

    user_id = get_user_id(user)

    roles = get_roles(user)

    is_admin = bool(
        set(roles).intersection({
            "ADMIN",
            "DISPATCHER"
        })
    )

    agent = await delivery_agents_collection.find_one({

        "_id": order["delivery_agent_id"]

    })

    is_assigned_agent = (

        agent is not None

        and str(agent.get("user_id")) == user_id

    )

    if not is_admin and not is_assigned_agent:

        raise HTTPException(
            status_code=403,
            detail="Not authorized to update this delivery"
        )

    current_status = order["status"]

    if new_status not in ALLOWED_TRANSITIONS.get(
        current_status,
        []
    ):

        raise HTTPException(

            status_code=409,

            detail=(
                f"Invalid transition: "
                f"{current_status} -> {new_status}"
            )

        )

    # Only admins/dispatchers may cancel an assigned order.

    if new_status == "CANCELLED" and not is_admin:

        raise HTTPException(
            status_code=403,
            detail="Only dispatchers can cancel orders"
        )

    now = datetime.now(timezone.utc)

    updated_order = await delivery_orders_collection.find_one_and_update(

        {

            "_id": ObjectId(order_id),

            "status": current_status

        },

        {

            "$set": {

                "status": new_status,

                "updated_at": now

            }

        },

        return_document=ReturnDocument.AFTER

    )

    if not updated_order:

        raise HTTPException(
            status_code=409,
            detail="Order changed concurrently; retry"
        )

    await audit_logs_collection.insert_one({

        "entity_type": "DELIVERY_ORDER",

        "entity_id": order_id,

        "action": "STATUS_CHANGED",

        "old_status": current_status,

        "new_status": new_status,

        "performed_by": user_id,

        "created_at": now

    })

    if new_status == "DELIVERED":

        await medical_requests_collection.update_one(

            {

                "_id": order["request_id"]

            },

            {

                "$set": {

                    "status": "COMPLETED",

                    "completed_at": now

                }

            }

        )

    if new_status == "CANCELLED":

        await medical_requests_collection.update_one(

            {

                "_id": order["request_id"]

            },

            {

                "$set": {

                    "status": "CANCELLED"

                }

            }

        )

    if new_status in {"DELIVERED", "CANCELLED"}:

        await delivery_agents_collection.update_one(

            {

                "_id": order["delivery_agent_id"],

                "current_order_id": ObjectId(order_id)

            },

            {

                "$set": {

                    "status": "AVAILABLE"

                },

                "$unset": {

                    "current_order_id": "",

                    "assigned_at": ""

                }

            }

        )

    try:

        await notify_user(

            order["requested_by"],

            "DELIVERY_STATUS_UPDATE",

            "Medicine Delivery Update",

            f"Your delivery status is now {new_status}.",

            {

                "order_id": order_id,

                "status": new_status

            }

        )

    except Exception:

        pass

    return {

        "success": True,

        "order_id": order_id,

        "old_status": current_status,

        "new_status": new_status

    }
