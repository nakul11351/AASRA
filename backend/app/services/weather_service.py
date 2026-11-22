import httpx


WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast"
)


async def get_current_weather(
    latitude: float,
    longitude: float,
):

    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude")

    params = {

        "latitude": latitude,

        "longitude": longitude,

        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation,"
            "wind_speed_10m"
        ),

        "wind_speed_unit": "kmh",

        "timezone": "auto",

    }

    async with httpx.AsyncClient(
        timeout=15
    ) as client:

        response = await client.get(
            WEATHER_URL,
            params=params,
        )

        response.raise_for_status()

    data = response.json()

    current = data.get("current")

    if not current:

        raise ValueError(
            "Weather data unavailable"
        )

    return {

        "temperature_c": current.get(
            "temperature_2m"
        ),

        "relative_humidity": current.get(
            "relative_humidity_2m"
        ),

        "precipitation_mm": current.get(
            "precipitation"
        ),

        "wind_speed_kmh": current.get(
            "wind_speed_10m"
        ),

        "weather_time": current.get(
            "time"
        ),

    }
