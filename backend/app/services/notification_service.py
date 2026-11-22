from datetime import datetime, timezone

from app.services.operational_collections import (
    notifications_collection,
    emergencies_collection
)

from app.services.connection_manager import manager


async def notify_user(
    user_id: str,
    notification_type: str,
    title: str,
    message: str,
    data: dict | None = None
):

    if not user_id:
        return None

    now = datetime.now(timezone.utc)

    document = {

        "user_id": str(user_id),

        "type": notification_type,

        "title": title,

        "message": message,

        "data": data or {},

        "is_read": False,

        "created_at": now

    }

    result = await notifications_collection.insert_one(
        document
    )

    document["_id"] = str(result.inserted_id)

    await manager.broadcast(

        f"user:{user_id}",

        {

            "type": "NEW_NOTIFICATION",

            "data": document

        }

    )

    return document


async def notify_order_assignment(order_data: dict):

    await notify_user(

        order_data.get("requested_by"),

        "DELIVERY_ASSIGNED",

        "Medicine Delivery Assigned",

        "A delivery agent has been assigned to your medicine request.",

        {

            "order_id": order_data.get("order_id"),

            "estimated_delivery_minutes": (
                order_data.get("estimated_total_minutes")
            )

        }

    )

    agent_user_id = order_data.get(
        "delivery_agent_user_id"
    )

    if agent_user_id:

        await notify_user(

            str(agent_user_id),

            "NEW_DELIVERY",

            "New Delivery Assigned",

            "A new medicine delivery has been assigned to you.",

            {

                "order_id": order_data.get("order_id")

            }

        )


async def notify_emergency_assignment(
    emergency_id: str,
    allocation_result: dict
):

    from bson import ObjectId

    if not ObjectId.is_valid(emergency_id):
        return

    emergency = await emergencies_collection.find_one({

        "_id": ObjectId(emergency_id)

    })

    if not emergency:
        return

    recipients = set()

    for field in (

        "user_id",

        "created_by",

        "requested_by",

        "patient_user_id"

    ):

        value = emergency.get(field)

        if value:

            recipients.add(str(value))

    for user_id in recipients:

        await notify_user(

            user_id,

            "AMBULANCE_ASSIGNED",

            "Ambulance Assigned",

            "An ambulance has been assigned to your emergency.",

            {

                "emergency_id": emergency_id,

                "ambulance_id": allocation_result.get(
                    "ambulance_id"
                ),

                "estimated_arrival_minutes": (
                    allocation_result.get(
                        "estimated_arrival_minutes"
                    )
                )

            }

        )
