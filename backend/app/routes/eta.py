from datetime import datetime
from zoneinfo import ZoneInfo

import httpx

from fastapi import APIRouter, HTTPException

from pydantic import BaseModel, Field

from app.services.osm_service import (
    get_road_route,
)

from app.services.weather_service import (
    get_current_weather,
)

from app.services.eta_model_service import (
    predict_eta,
    get_eta_model_status,
)


router = APIRouter(
    prefix="/eta",
    tags=["ETA Prediction"],
)


class Coordinate(BaseModel):

    latitude: float = Field(
        ge=-90,
        le=90,
    )

    longitude: float = Field(
        ge=-180,
        le=180,
    )


class ETARequest(BaseModel):

    origin: Coordinate

    destination: Coordinate


@router.post("/predict")
async def predict_ambulance_eta(
    request: ETARequest,
):

    origin = request.origin

    destination = request.destination

    # STEP 1: Calculate OSRM route.

    try:

        route = await get_road_route(

            origin.latitude,
            origin.longitude,

            destination.latitude,
            destination.longitude,

        )

    except (httpx.HTTPError, ValueError) as error:

        raise HTTPException(

            status_code=502,

            detail=f"Road routing failed: {error}",

        )

    # STEP 2: Fetch weather.

    weather = None

    weather_status = "UNAVAILABLE"

    try:

        weather = await get_current_weather(

            origin.latitude,
            origin.longitude,

        )

        weather_status = "AVAILABLE"

    except (
        httpx.HTTPError,
        ValueError,
        KeyError,
    ):

        # Continue with OSRM fallback or ML imputation.
        weather = None

    # STEP 3: Get current time in India.

    now = datetime.now(
        ZoneInfo("Asia/Kolkata")
    )

    # STEP 4: Prepare ML features.

    features = {

        "distance_km": route["distance_km"],

        "osrm_duration_min": route["duration_minutes"],

        "hour": now.hour,

        "day_of_week": now.weekday(),

        "temperature_c": (
            weather["temperature_c"]
            if weather else None
        ),

        "precipitation_mm": (
            weather["precipitation_mm"]
            if weather else None
        ),

        "wind_speed_kmh": (
            weather["wind_speed_kmh"]
            if weather else None
        ),

        "relative_humidity": (
            weather["relative_humidity"]
            if weather else None
        ),

    }

    # STEP 5: Predict using ML.

    ml_prediction = predict_eta(
        features
    )

    if ml_prediction is not None:

        predicted_eta = ml_prediction

        prediction_method = "RANDOM_FOREST"

    else:

        predicted_eta = route["duration_minutes"]

        prediction_method = "OSRM_FALLBACK"

    # STEP 6: Return result.

    return {

        "success": True,

        "distance_km": route["distance_km"],

        "osrm_eta_minutes": route["duration_minutes"],

        "predicted_eta_minutes": predicted_eta,

        "prediction_method": prediction_method,

        "weather_status": weather_status,

        "weather": weather,

        "model_status": get_eta_model_status(),

        "route_geometry": route["geometry"],

    }
