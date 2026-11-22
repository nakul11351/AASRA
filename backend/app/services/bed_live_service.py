import httpx

BASE_URL = "https://bed.live/api/v1"

TIMEOUT = 20


async def get_nearest_facilities(
    latitude: float,
    longitude: float,
    limit: int = 10
):
    """
    Find nearby medical facilities using bed.live.
    """

    params = {
        "lat": latitude,
        "lng": longitude,
        "limit": limit
    }

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:

        response = await client.get(
            f"{BASE_URL}/nearest",
            params=params
        )

        response.raise_for_status()

        return response.json()


async def search_facilities(
    query: str,
    country: str = None,
    limit: int = 10
):
    """
    Search medical facilities by name, city or state.
    """

    params = {
        "q": query,
        "limit": limit
    }

    if country:
        params["country"] = country.upper()

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:

        response = await client.get(
            f"{BASE_URL}/search",
            params=params
        )

        response.raise_for_status()

        return response.json()


async def get_facilities(
    country: str = None,
    limit: int = 100,
    offset: int = 0
):
    """
    Retrieve medical facilities by country.
    """

    params = {
        "limit": min(limit, 1000),
        "offset": offset
    }

    if country:
        params["country"] = country.upper()

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:

        response = await client.get(
            f"{BASE_URL}/facilities",
            params=params
        )

        response.raise_for_status()

        return response.json()


async def get_bed_live_statistics():
    """
    Retrieve bed.live dataset statistics.
    """

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:

        response = await client.get(
            f"{BASE_URL}/stats"
        )

        response.raise_for_status()

        return response.json()
