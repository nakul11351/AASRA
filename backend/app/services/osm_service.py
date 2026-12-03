import httpx

from typing import Sequence


OSRM_BASE_URL = "https://router.project-osrm.org"

REQUEST_TIMEOUT = 20


import math

def validate_coordinates(latitude: float, longitude: float):

    if not (
        math.isfinite(latitude)
        and math.isfinite(longitude)
    ):
        raise ValueError("Coordinates must be finite numbers")

    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude")


async def get_road_route(
    origin_lat: float,
    origin_lon: float,
    destination_lat: float,
    destination_lon: float,
):

    validate_coordinates(origin_lat, origin_lon)
    validate_coordinates(destination_lat, destination_lon)

    coordinates = (
        f"{origin_lon},{origin_lat};"
        f"{destination_lon},{destination_lat}"
    )

    url = f"{OSRM_BASE_URL}/route/v1/driving/{coordinates}"

    params = {
        "overview": "full",
        "steps": "true",
        "geometries": "geojson",
    }

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:

        response = await client.get(url, params=params)
        response.raise_for_status()

    data = response.json()

    if data.get("code") != "Ok" or not data.get("routes"):

        raise ValueError("No road route found")

    route = data["routes"][0]

    return {
        "distance_km": round(route["distance"] / 1000, 2),

        "duration_minutes": round(
            route["duration"] / 60,
            2
        ),

        "duration_seconds": route["duration"],

        "geometry": route["geometry"],

        "source": "OSRM",
    }


async def get_duration_matrix(
    ambulance_locations: Sequence[tuple[float, float]],
    destination: tuple[float, float],
):

    if not ambulance_locations:
        raise ValueError("No ambulance locations provided")

    if len(ambulance_locations) > 10:
        raise ValueError("Maximum 10 ambulance locations allowed")

    destination_lat, destination_lon = destination

    validate_coordinates(destination_lat, destination_lon)

    locations = list(ambulance_locations) + [destination]

    for latitude, longitude in locations:
        validate_coordinates(latitude, longitude)

    # OSRM requires longitude,latitude ordering.
    coordinates = ";".join(
        f"{longitude},{latitude}"
        for latitude, longitude in locations
    )

    source_indexes = ";".join(
        str(index)
        for index in range(len(ambulance_locations))
    )

    destination_index = len(ambulance_locations)

    url = f"{OSRM_BASE_URL}/table/v1/driving/{coordinates}"

    params = {
        "sources": source_indexes,
        "destinations": str(destination_index),
        "annotations": "duration,distance",
    }

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:

        response = await client.get(url, params=params)
        response.raise_for_status()

    data = response.json()

    if data.get("code") != "Ok":

        raise ValueError(
            f"OSRM Table API error: {data.get('code')}"
        )

    durations = data.get("durations", [])
    distances = data.get("distances", [])

    results = []

    for index, row in enumerate(durations):

        if not row:
            continue

        duration = row[0]

        if duration is None:
            continue

        distance = (
            distances[index][0]
            if index < len(distances) and distances[index]
            else None
        )

        if distance is None:
            continue

        results.append({
            "ambulance_index": index,

            "duration_seconds": duration,

            "duration_minutes": round(
                duration / 60,
                2
            ),

            "distance_km": round(
                distance / 1000,
                2
            ),
        })

    return sorted(
        results,
        key=lambda item: item["duration_seconds"]
    )
