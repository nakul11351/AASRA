from fastapi import HTTPException

from app.database import emergencies_collection
from app.services.osm_service import get_road_route


hospitals_collection = emergencies_collection.database["hospitals"]


async def recommend_hospitals(
    latitude: float,
    longitude: float,
    require_icu: bool = False
):
    """
    Recommend hospitals based on availability and road ETA.
    """

    query = {
        "available_beds": {"$gt": 0}
    }

    if require_icu:
        query["icu_beds"] = {"$gt": 0}

    hospitals = await hospitals_collection.find(query).to_list(
        length=200
    )

    if not hospitals:
        return []

    recommendations = []

    for hospital in hospitals:

        location = hospital.get("location", {})

        try:
            hospital_lat = float(location["latitude"])
            hospital_lon = float(location["longitude"])

            if not (
                -90 <= hospital_lat <= 90
                and -180 <= hospital_lon <= 180
            ):
                continue

            route = await get_road_route(
                origin_latitude=latitude,
                origin_longitude=longitude,
                destination_latitude=hospital_lat,
                destination_longitude=hospital_lon
            )

            recommendations.append({
                "hospital_id": str(hospital["_id"]),
                "name": hospital.get("name", "Unknown Hospital"),
                "available_beds": hospital.get("available_beds", 0),
                "icu_beds": hospital.get("icu_beds", 0),
                "distance_km": route["distance_km"],
                "estimated_travel_minutes": route["duration_minutes"],
                "facilities": hospital.get("facilities", [])
            })

        except (KeyError, TypeError, ValueError, RuntimeError):
            continue

    recommendations.sort(
        key=lambda hospital: hospital["estimated_travel_minutes"]
    )

    return recommendations
