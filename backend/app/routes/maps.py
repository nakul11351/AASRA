from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.osm_service import get_road_route

router = APIRouter(
    prefix="/maps",
    tags=["OpenStreetMap Routing"]
)


class RouteRequest(BaseModel):
    origin_latitude: float = Field(ge=-90, le=90)
    origin_longitude: float = Field(ge=-180, le=180)

    destination_latitude: float = Field(ge=-90, le=90)
    destination_longitude: float = Field(ge=-180, le=180)


@router.post("/route")
async def calculate_route(request: RouteRequest):

    try:
        result = await get_road_route(
            origin_latitude=request.origin_latitude,
            origin_longitude=request.origin_longitude,
            destination_latitude=request.destination_latitude,
            destination_longitude=request.destination_longitude
        )

        return {
            "success": True,
            "route": result
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )

    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        )
