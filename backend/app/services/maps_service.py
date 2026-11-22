import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

ROUTES_URL = (
    "https://routes.googleapis.com/directions/v2:computeRoutes"
)


async def calculate_route(
    origin_lat: float,
    origin_lng: float,
    destination_lat: float,
    destination_lng: float
):

    if not GOOGLE_MAPS_API_KEY:
        raise HTTPException(
            503,
            "Google Maps API key is not configured"
        )

    payload = {
        "origin": {
            "location": {
                "latLng": {
                    "latitude": origin_lat,
                    "longitude": origin_lng
                }
            }
        },
        "destination": {
            "location": {
                "latLng": {
                    "latitude": destination_lat,
                    "longitude": destination_lng
                }
            }
        },
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_AWARE"
    }

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GOOGLE_MAPS_API_KEY,
        "X-Goog-FieldMask": (
            "routes.duration,"
            "routes.distanceMeters,"
            "routes.polyline.encodedPolyline"
        )
    }

    try:

        async with httpx.AsyncClient(timeout=20) as client:

            response = await client.post(
                ROUTES_URL,
                json=payload,
                headers=headers
            )

        if response.status_code != 200:
            raise HTTPException(
                502,
                "Google Maps route calculation failed"
            )

        data = response.json()

        routes = data.get("routes", [])

        if not routes:
            raise HTTPException(
                404,
                "No route found"
            )

        route = routes[0]

        duration = route.get("duration", "0s")

        seconds = int(duration.rstrip("s"))

        return {
            "distance_meters": route.get("distanceMeters"),
            "distance_km": round(
                route.get("distanceMeters", 0) / 1000,
                2
            ),
            "duration_seconds": seconds,
            "duration_minutes": round(seconds / 60, 1),
            "encoded_polyline": route.get(
                "polyline", {}
            ).get("encodedPolyline")
        }

    except httpx.TimeoutException:
        raise HTTPException(
            504,
            "Google Maps request timed out"
        )

    except httpx.RequestError:
        raise HTTPException(
            502,
            "Unable to connect to Google Maps"
        )
