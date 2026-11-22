from datetime import datetime, timezone

from bson import ObjectId

from fastapi import HTTPException

from app.services.operational_collections import (
    ambulances_collection,
    delivery_agents_collection,
    location_history_collection
)


async def save_location(
    entity_type: str,
    entity_id: str,
    latitude: float,
    longitude: float,
    user_id: str
):

    if entity_type == "ambulance":

        collection = ambulances_collection

    elif entity_type == "delivery_agent":

        collection = delivery_agents_collection

    else:

        raise ValueError(
            "Invalid tracking entity type"
        )

    if not ObjectId.is_valid(entity_id):

        raise ValueError(
            "Invalid entity ID"
        )

    entity = await collection.find_one({

        "_id": ObjectId(entity_id)

    })

    if not entity:

        raise HTTPException(
            status_code=404,
            detail="Tracked entity not found"
        )

    # Ensure the user is authorized to publish this GPS location.

    owner_fields = [

        entity.get("user_id"),

        entity.get("driver_id"),

        entity.get("assigned_driver_id"),

    ]

    if not any(
        str(owner) == user_id
        for owner in owner_fields
        if owner is not None
    ):

        raise HTTPException(
            status_code=403,
            detail="User is not assigned to this vehicle"
        )

    now = datetime.now(timezone.utc)

    location = {

        "latitude": latitude,

        "longitude": longitude,

    }

    await collection.update_one(

        {"_id": ObjectId(entity_id)},

        {

            "$set": {

                "location": location,

                "last_location_update": now,

            }

        }

    )

    await location_history_collection.insert_one({

        "entity_type": entity_type,

        "entity_id": entity_id,

        "user_id": user_id,

        "location": location,

        "recorded_at": now

    })

    return {

        "entity_type": entity_type,

        "entity_id": entity_id,

        "location": location,

        "recorded_at": now.isoformat()

    }
