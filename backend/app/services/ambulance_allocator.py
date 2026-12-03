import math
import logging

from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException
from pymongo import ReturnDocument

from app.database import (
    ambulances_collection,
    emergencies_collection,
)

from app.services.osm_service import get_duration_matrix


logger = logging.getLogger(__name__)

MAX_AMBULANCE_CANDIDATES = 10


# --------------------------------------------------
# HAVERSINE DISTANCE
# --------------------------------------------------

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate straight-line distance between GPS coordinates.
    Returns distance in kilometers.
    """

    radius = 6371.0

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )

    a = min(1.0, max(0.0, a))

    return 2 * radius * math.asin(math.sqrt(a))


# --------------------------------------------------
# COORDINATE EXTRACTION
# --------------------------------------------------

def extract_coordinates(document):
    """
    Supports:
    1. Top-level latitude/longitude.
    2. location.latitude/longitude.
    3. current_location.latitude/longitude.
    4. pickup_location.latitude/longitude.
    """

    if not isinstance(document, dict):
        return None

    # Top-level coordinates
    coordinate_pairs = [
        (
            document.get("latitude"),
            document.get("longitude"),
        )
    ]

    # Nested coordinates
    for field in (
        "location",
        "current_location",
        "pickup_location",
    ):
        location = document.get(field)

        if isinstance(location, dict):
            coordinate_pairs.append(
                (
                    location.get("latitude"),
                    location.get("longitude"),
                )
            )

    for latitude, longitude in coordinate_pairs:

        if latitude is None or longitude is None:
            continue

        try:
            latitude = float(latitude)
            longitude = float(longitude)

        except (TypeError, ValueError):
            continue

        if (
            math.isfinite(latitude)
            and math.isfinite(longitude)
            and -90 <= latitude <= 90
            and -180 <= longitude <= 180
        ):
            return latitude, longitude

    return None


# --------------------------------------------------
# ROUTE VALIDATION
# --------------------------------------------------

def validate_route(route, candidate_count):

    if not isinstance(route, dict):
        return False

    index = route.get("ambulance_index")

    if (
        not isinstance(index, int)
        or isinstance(index, bool)
        or index < 0
        or index >= candidate_count
    ):
        return False

    try:
        distance = float(route.get("distance_km"))
        duration = float(route.get("duration_minutes"))

    except (TypeError, ValueError):
        return False

    if (
        not math.isfinite(distance)
        or not math.isfinite(duration)
        or distance < 0
        or duration < 0
    ):
        return False

    return True


# --------------------------------------------------
# RELEASE RESERVED AMBULANCE
# --------------------------------------------------

async def release_ambulance(
    ambulance_id,
    emergency_object_id,
):
    """
    Roll back an ambulance reservation if emergency
    assignment fails.
    """

    try:

        result = await ambulances_collection.update_one(
            {
                "_id": ambulance_id,
                "status": "ASSIGNED",
                "current_emergency_id": emergency_object_id,
            },
            {
                "$set": {
                    "status": "AVAILABLE",
                },
                "$unset": {
                    "current_emergency_id": "",
                    "assigned_at": "",
                },
            },
        )

        if result.modified_count == 0:
            logger.error(
                "Ambulance rollback did not modify document: %s",
                str(ambulance_id),
            )

    except Exception:
        logger.exception(
            "Failed to release ambulance: %s",
            str(ambulance_id),
        )


# --------------------------------------------------
# MAIN AMBULANCE ALLOCATION
# --------------------------------------------------

async def allocate_ambulance(emergency_id: str):
    """
    Allocate the available ambulance with the lowest
    OSRM road travel time.
    """

    # STEP 1: Validate emergency ID

    try:
        emergency_object_id = ObjectId(emergency_id)

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid emergency ID",
        )

    # STEP 2: Fetch emergency

    emergency = await emergencies_collection.find_one(
        {
            "_id": emergency_object_id,
        }
    )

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

    # STEP 3: Fetch available ambulances

    cursor = ambulances_collection.find(
        {
            "status": "AVAILABLE",
        }
    )

    ambulances = await cursor.to_list(length=200)

    if not ambulances:
        raise HTTPException(
            status_code=404,
            detail="No available ambulances",
        )

    # STEP 4: Calculate straight-line distances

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

        candidates.append(
            {
                "ambulance": ambulance,
                "location": location,
                "straight_distance_km": distance,
            }
        )

    candidates.sort(
        key=lambda item: item["straight_distance_km"]
    )

    candidates = candidates[:MAX_AMBULANCE_CANDIDATES]

    if not candidates:
        raise HTTPException(
            status_code=404,
            detail="No ambulance has valid GPS coordinates",
        )

    # STEP 5: Get OSRM road duration matrix

    ambulance_locations = [
        item["location"]
        for item in candidates
    ]

    try:

        route_results = await get_duration_matrix(
            ambulance_locations,
            emergency_location,
        )

    except Exception:
        logger.exception("OSRM routing failed")

        raise HTTPException(
            status_code=502,
            detail="Road routing service is unavailable",
        )

    if not route_results:
        raise HTTPException(
            status_code=404,
            detail="No ambulance has a valid road route",
        )

    # STEP 6: Validate and sort routes by road ETA

    valid_routes = [
        route
        for route in route_results
        if validate_route(route, len(candidates))
    ]

    valid_routes.sort(
        key=lambda route: (
            float(route["duration_minutes"]),
            float(route["distance_km"]),
        )
    )

    if not valid_routes:
        raise HTTPException(
            status_code=404,
            detail="No valid road routes found",
        )

    # STEP 7: Try ambulances in ascending ETA order

    for route in valid_routes:

        index = route["ambulance_index"]

        ambulance = candidates[index]["ambulance"]

        ambulance_id = ambulance["_id"]

        now = datetime.now(timezone.utc)

        # STEP 8: Atomically reserve ambulance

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
                },
            },
            return_document=ReturnDocument.AFTER,
        )

        if reserved_ambulance is None:
            continue

        try:

            # STEP 9: Atomically update emergency

            updated_emergency = await emergencies_collection.find_one_and_update(
                {
                    "_id": emergency_object_id,
                    "status": "PENDING",
                },
                {
                    "$set": {
                        "status": "ASSIGNED",
                        "ambulance_id": ambulance_id,
                        "estimated_distance_km": float(
                            route["distance_km"]
                        ),
                        "estimated_arrival_minutes": float(
                            route["duration_minutes"]
                        ),
                        "assigned_at": now,
                        "assignment_method": "OSRM_TABLE",
                    },
                },
                return_document=ReturnDocument.AFTER,
            )

            if updated_emergency is None:
                raise HTTPException(
                    status_code=409,
                    detail="Emergency was already assigned",
                )

        except Exception:

            # STEP 10: Rollback ambulance reservation

            await release_ambulance(
                ambulance_id,
                emergency_object_id,
            )

            raise

        # STEP 11: Successful allocation

        logger.info(
            "Ambulance %s allocated to emergency %s",
            str(ambulance_id),
            emergency_id,
        )

        return {
            "success": True,
            "message": "Ambulance allocated successfully",
            "emergency_id": str(emergency_object_id),
            "ambulance_id": str(ambulance_id),
            "estimated_distance_km": float(
                route["distance_km"]
            ),
            "estimated_arrival_minutes": float(
                route["duration_minutes"]
            ),
            "allocation_method": "OSRM_TABLE",
            "status": "ASSIGNED",
        }

    # STEP 12: No ambulance could be reserved

    raise HTTPException(
        status_code=409,
        detail="All shortlisted ambulances were reserved by other requests",
    )
