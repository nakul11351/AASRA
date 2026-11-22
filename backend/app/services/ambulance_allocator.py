import math

from datetime import datetime, timezone

from bson import ObjectId

from fastapi import HTTPException

from pymongo import ReturnDocument

from app.database import (
    ambulances_collection,
    emergencies_collection,
)

from app.services.osm_service import get_duration_matrix


MAX_AMBULANCE_CANDIDATES = 10


def haversine_distance(
    lat1,
    lon1,
    lat2,
    lon2,
):

    radius = 6371

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        +
        math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )

    return 2 * radius * math.asin(math.sqrt(a))


def extract_coordinates(document):

    for field in (
        "location",
        "current_location",
        "pickup_location",
    ):

        location = document.get(field)

        if not isinstance(location, dict):
            continue

        latitude = location.get("latitude")
        longitude = location.get("longitude")

        if latitude is None or longitude is None:
            continue

        latitude = float(latitude)
        longitude = float(longitude)

        if -90 <= latitude <= 90 and -180 <= longitude <= 180:

            return latitude, longitude

    return None


async def allocate_ambulance(emergency_id: str):

    # Validate emergency ID.

    try:

        emergency_object_id = ObjectId(emergency_id)

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Invalid emergency ID",
        )

    # Fetch emergency.

    emergency = await emergencies_collection.find_one({
        "_id": emergency_object_id
    })

    if not emergency:

        raise HTTPException(
            status_code=404,
            detail="Emergency not found",
        )

    if emergency.get("status") != "PENDING":

        raise HTTPException(
            status_code=409,
            detail="Emergency is not pending",
        )

    emergency_location = extract_coordinates(emergency)

    if emergency_location is None:

        raise HTTPException(
            status_code=400,
            detail="Emergency location is missing or invalid",
        )

    # Get available ambulances.

    cursor = ambulances_collection.find({
        "status": "AVAILABLE"
    })

    ambulances = await cursor.to_list(length=200)

    if not ambulances:

        raise HTTPException(
            status_code=404,
            detail="No available ambulances",
        )

    # Calculate straight-line distance for shortlisting.

    candidates = []

    for ambulance in ambulances:

        location = extract_coordinates(ambulance)

        if location is None:
            continue

        latitude, longitude = location

        distance = haversine_distance(
            latitude,
            longitude,
            emergency_location[0],
            emergency_location[1],
        )

        candidates.append({
            "ambulance": ambulance,
            "location": location,
            "straight_distance_km": distance,
        })

    candidates.sort(
        key=lambda item: item["straight_distance_km"]
    )

    candidates = candidates[:MAX_AMBULANCE_CANDIDATES]

    if not candidates:

        raise HTTPException(
            status_code=404,
            detail="No ambulance has valid GPS coordinates",
        )

    # Get road duration matrix.

    ambulance_locations = [
        item["location"]
        for item in candidates
    ]

    try:

        route_results = await get_duration_matrix(
            ambulance_locations,
            emergency_location,
        )

    except Exception as error:

        raise HTTPException(
            status_code=502,
            detail=f"Road routing failed: {error}",
        )

    if not route_results:

        raise HTTPException(
            status_code=404,
            detail="No ambulance has a valid road route",
        )

    # Try ambulances in ascending road ETA order.

    for route in route_results:

        index = route["ambulance_index"]

        ambulance = candidates[index]["ambulance"]

        ambulance_id = ambulance["_id"]

        now = datetime.now(timezone.utc)

        # Atomic reservation.

        reserved_ambulance = await ambulances_collection.find_one_and_update(

            {
                "_id": ambulance_id,
                "status": "AVAILABLE",
            },

            {
                "$set": {
                    "status": "ASSIGNED",
                    "current_emergency_id": emergency_object_id,
                    "assigned_at": now,
                }
            },

            return_document=ReturnDocument.AFTER,
        )

        if not reserved_ambulance:
            continue

        try:

            updated_emergency = await emergencies_collection.find_one_and_update(

                {
                    "_id": emergency_object_id,
                    "status": "PENDING",
                },

                {
                    "$set": {
                        "status": "ASSIGNED",

                        "ambulance_id": ambulance_id,

                        "estimated_distance_km": route["distance_km"],

                        "estimated_arrival_minutes": (
                            route["duration_minutes"]
                        ),

                        "assigned_at": now,

                        "assignment_method": "OSRM_TABLE",
                    }
                },

                return_document=ReturnDocument.AFTER,
            )

            if updated_emergency is None:

                raise HTTPException(
                    status_code=409,
                    detail="Emergency was already assigned",
                )

        except Exception:

            # Roll back ambulance reservation if emergency update fails.

            await ambulances_collection.update_one(

                {
                    "_id": ambulance_id,
                    "status": "ASSIGNED",
                    "current_emergency_id": emergency_object_id,
                },

                {
                    "$set": {
                        "status": "AVAILABLE"
                    },

                    "$unset": {
                        "current_emergency_id": "",
                        "assigned_at": "",
                    }
                },
            )

            raise

        return {
            "success": True,

            "message": "Ambulance allocated successfully",

            "emergency_id": str(emergency_object_id),

            "ambulance_id": str(ambulance_id),

            "estimated_distance_km": route["distance_km"],

            "estimated_arrival_minutes": route["duration_minutes"],

            "allocation_method": "OSRM_TABLE",
        }

    raise HTTPException(
        status_code=409,
        detail="All shortlisted ambulances were reserved by other requests",
    )
