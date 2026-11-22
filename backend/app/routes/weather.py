from fastapi import APIRouter, HTTPException, Query

from app.services.weather_service import (
    get_current_weather,
)


router = APIRouter(
    prefix="/weather",
    tags=["Weather"],
)


@router.get("/current")
async def current_weather(

    latitude: float = Query(
        ge=-90,
        le=90,
    ),

    longitude: float = Query(
        ge=-180,
        le=180,
    ),

):

    try:

        weather = await get_current_weather(
            latitude,
            longitude,
        )

        return {

            "success": True,

            "source": "Open-Meteo",

            "weather": weather,

        }

    except Exception as error:

        raise HTTPException(

            status_code=502,

            detail=f"Weather service failed: {error}",

        )
